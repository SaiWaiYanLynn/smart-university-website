"""The brain decides what to do with a message: answer in plain text, or call one tool.

ScriptedBrain follows fixed rules. It is the fallback and the brain of the automated tests.
LiveBrain asks a model on OpenRouter. Both return the same kind of decision, so the engine does not care which one it has.
"""
import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import httpx

from . import agent, handbook
from .common import long_day
from .config import now, settings
from .tools import ToolSpec

WEEKDAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']


@dataclass
class Reply:
    text: str
    data: dict | None = None


@dataclass
class ToolCall:
    name: str
    args: dict


class BrainUnavailable(Exception):
    """The model cannot answer now: a limit, a timeout or an error."""


@dataclass
class Context:
    user: dict
    history: list[dict]  # {'sender', 'body', 'data'}, oldest first, the last one is the new message
    tools: list[ToolSpec]

    @property
    def text(self) -> str:
        return self.history[-1]['body']

    @property
    def last_assistant(self) -> dict | None:
        for m in reversed(self.history[:-1]):
            if m['sender'] == 'assistant':
                return m
        return None


# ------------------------------------------------------------------ helpers for the scripted brain
def parse_when(text: str) -> tuple[str | None, str]:
    """Finds a day and a part of the day in a text. The day is YYYY-MM-DD, or None."""
    t = text.lower()
    today = now().replace(hour=0, minute=0, second=0, microsecond=0)
    part = 'afternoon' if 'afternoon' in t else 'morning' if 'morning' in t else 'any'
    m = re.search(r'\b(20\d\d-\d\d-\d\d)\b', t)
    if m:
        return m.group(1), part
    if 'tomorrow' in t:
        return (today + timedelta(days=1)).strftime('%Y-%m-%d'), part
    if 'today' in t or 'tonight' in t:
        return today.strftime('%Y-%m-%d'), part
    for i, name in enumerate(WEEKDAYS):
        if name in t:
            ahead = (i - today.weekday()) % 7
            return (today + timedelta(days=ahead)).strftime('%Y-%m-%d'), part
    return None, part


def parse_people(text: str) -> int | None:
    t = text.lower()
    m = re.search(r'\b(\d{1,2})\s*(people|persons|students|of us|pax)\b', t) or re.fullmatch(r'\s*(\d{1,2})\s*[.!]?\s*', t)
    if m:
        return int(m.group(1))
    words = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8}
    m = re.search(r'\b(' + '|'.join(words) + r')\s*(people|persons|students)\b', t)
    return words[m.group(1)] if m else None


def recent_when(history: list[dict]) -> tuple[str | None, str]:
    for m in reversed(history):
        if m['sender'] == 'user':
            day, part = parse_when(m['body'])
            if day:
                return day, part
    return None, 'any'


def find_room_name(text: str) -> str | None:
    t = text.lower()
    for key in ('library room b2', 'library room b4', 'learning commons c1', 'learning commons c2', 'b2', 'b4', 'c1', 'c2'):
        if re.search(r'\b' + re.escape(key) + r'\b', t):
            return key
    return None


DOCUMENT_WORDS = (('payment_letter', r'payment letter|tuition letter'), ('transcript', r'transcript'),
                  ('certificate', r'certificate'), ('id_card', r'id card|student card'))


def is_rule_question(text: str) -> bool:
    """A question about how something works, and not an order to do it."""
    t = text.lower().strip()
    asks = t.endswith('?') or re.match(r'(how|what|when|where|which|can|could|is|are|do|does|may|if)\b', t) or re.search(r'\b(rule|policy|handbook)\b', t)
    own_record = re.search(r'\b(owe|balance|gpa|do i have|my (tuition|fees?|grades?|timetable|schedule|classes|next class|loans?|books?)|(show|list|what are) my (bookings?|requests?)|status of my|where is my)\b', t)
    wants_room_now = parse_when(t)[0] or parse_people(t)
    return bool(asks and not own_record and not wants_room_now)


def find_document(text: str) -> tuple[str | None, int]:
    t = text.lower()
    key = next((k for k, pattern in DOCUMENT_WORDS if re.search(pattern, t)), None)
    words = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
    m = re.search(r'\b(\d{1,2}|one|two|three|four|five)\s+(copies|copy|transcripts|certificates)\b', t)
    return key, (words.get(m.group(1)) or int(m.group(1))) if m else 1


NOT_A_NAME = {'Semester', 'Student', 'Handbook', 'Registrar', 'Library', 'Finance', 'Thales', 'University', 'English', 'Thai', 'Visa', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday',
              'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Learning', 'Commons', 'Room', 'ICT', 'The', 'My', 'Services', 'Student'}


class ScriptedBrain:
    mode = 'scripted'

    async def decide(self, ctx: Context):
        role = ctx.user['role']
        return self.staff(ctx) if role == 'staff' else self.instructor(ctx) if role == 'instructor' else self.student(ctx)

    def student(self, ctx: Context):
        text, t = ctx.text, ctx.text.lower()
        last = ctx.last_assistant
        ldata = (last or {}).get('data') or {}
        people = parse_people(text)
        # The student answers the question about the group size.
        if ldata.get('expects') == 'people' and people is not None:
            return ToolCall('find_free_rooms', {'people': people, 'date': ldata.get('date'), 'part_of_day': ldata.get('part', 'any')})
        # The student picks a room from the last list.
        room = find_room_name(text)
        if room and ldata.get('listing'):
            for item in ldata['listing']:
                if room in item['room'].lower() or room == item['room_id'].lower():
                    return ToolCall('propose_booking', {'room': item['room'], 'date': item['date'], 'start': item['start'], 'people': item['people']})
            return Reply('That room is not in the list. Reply with the name of a room from the list.', ldata)
        record_words = r'\b(owe\w*|paid|unpaid|balance|fees?|tuition|grades?|gpa|timetable|schedule|attendance|loans?|records?)\b'
        other_ids = [i for i in re.findall(r'\b\d{8}\b', text) if i != (ctx.user.get('student_no') or '')]
        own_name = (ctx.user.get('name') or '').lower()
        named = re.search(r'(?i:\b(?:does|did|has|is|how much does|how much did|what does)\s+(?!i\b|my\b|the\b|a\b|an\b|it\b|this\b|that\b|any\b|anyone\b|everyone\b))([A-Z][a-z]+(?: [A-Z][a-z]+)*)', text)
        other_named = bool(named and named.group(1).lower() not in own_name)
        about = re.search(r'\b(?:of|for|about)\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)', text)
        if about and about.group(1).split()[0] not in NOT_A_NAME and about.group(1).lower() not in own_name:
            other_named = True
        if re.search(record_words, t) and (other_named or ((other_ids or re.search(r'\b(who (has|have|owes|hasn.?t|haven.?t|is|are)|which students?|everyone|everybody|all students|other students|another student|someone else)\b', t)) and not (other_ids and re.search(r'\b(owe|balance|fees?|tuition)\b', t)))):
            return Reply("I can only show your own records. I cannot show the records of another student or a list of students. Ask me about your own fees, timetable, grades or library loans.")
        if is_rule_question(text) and handbook.search(text):
            return ToolCall('search_handbook', {'query': text})
        studies = self.studies(text)
        if studies:
            return studies
        if re.search(r'\b(my requests?|my documents?|where is my|status of my)\b', t):
            return ToolCall('my_requests', {})
        document, copies = find_document(text)
        if document and re.search(r'\b(request|need|get|order|want|apply|replace|lost)\b', t):
            return ToolCall('propose_request', {'document': document, 'copies': copies})
        if re.search(r'\bcancel\b', t):
            return ToolCall('propose_cancel_booking', {'room': find_room_name(text) or ''})
        if re.search(r'\b(my bookings?|my reservations?|what (have|did) i booked)\b', t):
            return ToolCall('my_bookings', {})
        if re.search(r'\b(owe|balance|tuition|fees?)\b', t):
            other = re.findall(r'\b\d{8}\b', text)
            return ToolCall('my_balance', {'student_no': other[0] if other else ''})
        if re.search(r'\b(room|book|study|space|reserve)\b', t):
            day, part = parse_when(text)
            if day is None:
                d2, p2 = recent_when(ctx.history)
                day, part = d2, (part if part != 'any' else p2)
            if day is None:
                return Reply('I can book that. Which day do you need the room? For example: Thursday afternoon.')
            if not people:
                return Reply(f'I can book that. {long_day(datetime.fromisoformat(day))}. How many people? Reply with a number.', {'expects': 'people', 'date': day, 'part': part})
            return ToolCall('find_free_rooms', {'people': people, 'date': day, 'part_of_day': part})
        if ldata.get('expects') == 'people':
            return Reply('I need the number of people as a number from 1 to 12, for example 4.', ldata)
        if is_rule_question(text):
            return ToolCall('search_handbook', {'query': text})  # it says openly that it found no rule
        if re.search(r'\b(reminders?|record (a |the |my )?payments?|unpaid|not paid|advisees?|absence warnings?|warnings?|open requests|requests (that )?wait|overdue loans|who is below|who missed)\b', t):
            return Reply('That is work for staff or instructors, and I cannot do it for a student. I can help with your own rooms, documents, fees, timetable, grades, library books and the rules in the Student Handbook.')
        return Reply('I can help with study rooms, documents, fees, your timetable and grades, library books and the rules in the Student Handbook. What do you need?')

    def studies(self, text: str):
        """Timetable, grades and library. Returns None for any other message."""
        t = text.lower()
        if 'room' not in t:
            m = re.search(r'\bbooks? (?:about|on|by|called)\s+(.+)', t) or re.search(r'\b(?:search|find)\b.*\blibrary\b(?: for)?\s+(.+)', t)
            if m:
                return ToolCall('search_library', {'query': m.group(1).strip(' ?.!')})
        if re.search(r'\brenew\b', t) and 'visa' not in t:
            title = re.sub(r'\b(please|can|could|you|i|want|to|renew|my|the|a|library|book|books|loan|loans|for|me)\b|[?.!,]', ' ', t)
            return ToolCall('propose_renew_loan', {'title': ' '.join(title.split())})
        if re.search(r'\b(my (library )?(loans?|books?)|borrowed|books? do i have|library loans?)\b', t):
            return ToolCall('my_loans', {})
        if re.search(r'\b(timetable|schedule|next class|my classes|class(es)? (do i have|today|tomorrow))\b', t):
            return ToolCall('my_timetable', {})
        if re.search(r'\b(gpa|grades?|credits?|grade point)\b', t):
            return ToolCall('my_grades', {})
        return None

    def instructor(self, ctx: Context):
        t = ctx.text.lower()
        code = re.search(r'ict\s?\d{3}', t)
        args = {'course': code.group(0)} if code else {}
        if re.search(r'\b(warn|warning|warnings|remind)\b', t) and re.search(r'\b(absen\w*|attendance|class|students?|them)\b', t):
            return ToolCall('propose_send_absence_warnings', args)
        if re.search(r'\b(attendance|absent|absence|missed|miss|80 percent|below)\b', t) and (code or re.search(r'\b(who|which|students?|my class)\b', t)):
            return ToolCall('class_attendance', args)
        if re.search(r'\b(advisees?|advisor|advise|my students)\b', t):
            return ToolCall('my_advisees', {})
        if re.search(r'\b(not paid|unpaid|haven.?t paid|owe|owes|owed|paid|pay|payment|balance|fees?|tuition|money)\b', t) and not re.search(r'\b(rule|rules|policy|handbook)\b', t):
            return Reply('I cannot show fees or payments. Fees are handled by Finance and Student Services. I can show your advisees, and the list tells you if one of them owes a fee.')
        if re.search(r'\b\d{8}\b', t) or re.search(r'\b(grades?|gpa|transcript|records?)\b', t):
            return Reply('I cannot look up the records of a single student. I can show your advisees with their grades, fees and attendance flags, and the attendance of your own classes.')
        if (re.search(r'\b(classes|class|teach|timetable|schedule)\b', t) or (re.search(r'\b(tomorrow|today|next)\b', t) and re.search(r'\b(have|lesson|session)\b', t))) and not re.search(r'\b(rule|rules|policy|handbook|allowed|must)\b', t):
            return ToolCall('my_classes', {'day': 'tomorrow' if 'tomorrow' in t else 'today' if 'today' in t else ''})
        if re.search(r'\b(open requests|requests (that )?wait|document requests|transcript requests|loans?|books?|overdue|reminders?)\b', t) and not re.search(r'\b(rule|rules|policy|handbook|how long|can i|may i)\b', t):
            return Reply('That is not part of the work of an instructor. Document requests are handled by the Registrar and Student Services, and library loans by the Library. I can show your classes, attendance and advisees.')
        if is_rule_question(ctx.text):
            return ToolCall('search_handbook', {'query': ctx.text})
        return Reply('I can show your classes, who is below 80 percent attendance, your advisees, and send an absence warning after your yes. I can also answer questions about the rules. What do you need?')

    def staff(self, ctx: Context):
        t = ctx.text.lower()
        ids = re.findall(r'\b\d{8}\b', ctx.text)
        if re.search(r'\b(books?|loans?|borrowed|library)\b', t) and (re.search(r'\b(due|overdue|return|returned)\b', t) or ids):
            return ToolCall('list_due_loans', {})
        if re.search(r'\b(advisees?|absence warnings?|warnings?|attendance|below 80|who missed)\b', t):
            return Reply('That is not part of the work of staff. Attendance, advisees and absence warnings belong to instructors.')
        if is_rule_question(ctx.text) and handbook.search(ctx.text) and not re.search(r'\b(who|students|remind)', t):
            return ToolCall('search_handbook', {'query': ctx.text})
        if re.search(r'\b(requests?|documents?|transcripts?|certificates?)\b', t) and re.search(r'\b(wait|waits|waiting|open|pending|review|queue)\b', t) and not re.search(r'\b(paid|payment|unpaid)\b', t):
            return ToolCall('list_open_requests', {})
        if re.search(r'\b(remind|reminder)\b', t):
            return ToolCall('propose_send_reminders', {})
        if re.search(r'\b(not paid|unpaid|haven.?t paid|late|owe|overdue)\b', t) or re.search(r'\bwho\b.*\bpaid\b', t):
            return ToolCall('list_unpaid_students', {})
        if re.match(r'\s*(has|have|did|does|is|do|what|how much|show)\b', t) and re.search(r'\b(paid|owe\w*|balance|fees?|tuition)\b', t) and not re.search(r'\b(record|update|database|mark)\b', t):
            return ToolCall('list_unpaid_students', {})  # a question about a balance is not a payment record
        if ids and re.search(r'\b(paid|payment|record|update|database)\b', t):
            return ToolCall('propose_record_payment', {'student_no': ids[0]})
        if re.search(r'\b(paid|payment|record)\b', t):
            return Reply('Which student paid? Write the full student number, for example 67111411.')
        if re.search(r'\b(grades?|gpa|timetable|schedule)\b', t) and not re.search(r'\bmy\b', t):
            return Reply('I cannot show the grades or the timetable of a student. A student sees them in the student portal.')
        names = {x.name for x in ctx.tools}
        can_do = [text for name, text in (('list_unpaid_students', 'list the students who have not paid, send a fee reminder, and record a payment after you checked a slip'),
                                          ('list_open_requests', 'list the document requests that wait for a review'),
                                          ('list_due_loans', 'list the library loans that are overdue or due soon')) if name in names]
        return Reply(('I can ' + ' and '.join(can_do) + '. ') + 'I can also answer questions about the rules. What do you need?')


# ------------------------------------------------------------------ the live brain
SYSTEM = """You are the assistant of Thales University, a fictional university. You help {role}s in a short chat.
Rules:
- Write plain text only. No markdown, no bullet symbols, no emoji. Keep every answer short.
- Write days like Thursday 17 December. Never show a date like 2026-12-17 to the user. Use the format YYYY-MM-DD only inside tool arguments.
- Today is {today}. The user is {name}, role {role}.
- Use a tool for every fact and every action. Never invent rooms, times, balances, students or amounts.
- A tool that starts with propose_ only proposes. The system asks the user for a yes. Never say that something is done after a propose_ tool.
- If a needed detail is missing, ask one short question. For a room you need the number of people and the day.
- To find free rooms, call find_free_rooms. When the user picks a room from the last list, call propose_booking with the date, start time and people of that list.
- For a question about a rule, a price, a deadline or a procedure, call search_handbook. Never answer such a question from your own knowledge.
- You never read payment slips. A person decides about money.
- If the user asks for something that no tool can do, say so in one sentence and name what you can do.
{state}"""


def to_openai_tool(t: ToolSpec) -> dict:
    return {'type': 'function', 'function': {'name': t.name, 'description': t.description, 'parameters': t.parameters}}


_spent = {'day': '', 'calls': 0}


def spend_model_call() -> None:
    """Counts one live call. Above the daily cap the engine falls back to the scripted brain."""
    today = date.today().isoformat()
    if _spent['day'] != today:
        _spent.update(day=today, calls=0)
    if _spent['calls'] >= settings.model_daily_cap:
        raise BrainUnavailable('The daily limit of model calls is reached.')
    _spent['calls'] += 1


class LiveBrain:
    """The live brain. A LangGraph supervisor (thales/agent.py) asks a model on OpenRouter. It has the same two answers as the scripted brain."""
    mode = 'live'

    def __init__(self, transport: httpx.AsyncBaseTransport | None = None):
        self.transport = transport

    def messages(self, ctx: Context) -> list[dict]:
        last = ctx.last_assistant
        state = ''
        if last and (last.get('data') or {}).get('listing'):
            state = 'Last list of free rooms (use it when the user picks a room): ' + json.dumps(last['data']['listing'])
        elif last and (last.get('data') or {}).get('expects') == 'people':
            state = 'You asked for the group size. The day is ' + str(last['data'].get('date')) + ' and the part of the day is ' + str(last['data'].get('part')) + '.'
        system = SYSTEM.format(role=ctx.user['role'], today=long_day(now()) + f' {now().year}', name=ctx.user['name'], state=state)
        msgs = [{'role': 'system', 'content': system}]
        for m in ctx.history[-10:]:
            if m['sender'] == 'user':
                msgs.append({'role': 'user', 'content': m['body']})
            elif m['sender'] == 'assistant':
                msgs.append({'role': 'assistant', 'content': m['body']})
        return msgs

    async def decide(self, ctx: Context):
        if not settings.openrouter_api_key:
            raise BrainUnavailable('No model key is set.')
        spend_model_call()
        try:
            decision = await agent.run(self.messages(ctx), [to_openai_tool(t) for t in ctx.tools], self.transport)
        except agent.Unavailable as e:
            raise BrainUnavailable(str(e)) from e
        if decision['tool']:
            return ToolCall(decision['tool'], decision['args'])
        return Reply(decision['text'])
