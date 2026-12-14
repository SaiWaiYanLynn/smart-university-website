"""One turn of a chat with the assistant.

The order of a turn: store the message, stop if a person owns the chat, hand a payment slip to staff,
answer a yes or a no for a waiting write, or ask the brain. A write only runs after a yes, and the code decides that, not the model.
"""
import json
import re
import sqlite3
from datetime import datetime

from . import tools as T
from .brains import BrainUnavailable, Context, LiveBrain, Reply, ScriptedBrain, ToolCall
from .common import audit, notify, parse
from .rights import OWNER, can
from .config import now, settings
from .db import iso, tx

YES_WORDS = {'yes', 'y', 'yeah', 'yep', 'yup', 'ok', 'okay', 'sure', 'confirm', 'ahead'}
POLITE = {'please', 'go', 'do', 'it', 'that', 'this', 'the', 'thanks', 'thank', 'you'}
# The words that name the action which waits. A verb alone is a yes, for example "book it".
ACTION = {'propose_booking': ({'book'}, {'room', 'booking'}),
          'propose_cancel_booking': ({'cancel'}, {'room', 'booking'}),
          'propose_record_payment': ({'record', 'update'}, {'payment', 'database'}),
          'propose_renew_loan': ({'renew'}, {'book', 'loan'}),
          'propose_send_reminders': ({'send'}, {'them', 'reminder', 'reminders'}),
          'propose_send_absence_warnings': ({'send'}, {'them', 'warning', 'warnings'}),
          'propose_request': ({'request', 'submit', 'order', 'send'}, {'document', 'transcript', 'certificate', 'letter', 'card'})}
NO = re.compile(r"^\s*(no|nope|n|cancel|stop|don'?t|do not|not now|never mind|no,? (thanks|thank you|don'?t))\s*[.!]*\s*$", re.I)
HELP = re.compile(r'^\s*/?(help|start|menu)\s*[.!?]*\s*$', re.I)
HELP_TEXT = {
    'student': 'Here is what I can do for you:\nBook or cancel a study room.\nRequest a document, for example a transcript.\nShow your fee balance, timetable, grades and library loans.\nRenew a library book, or search the catalogue.\n'
               'Answer questions about the rules in the Student Handbook.\nSend a photo of your payment slip, and a staff member checks it.\nBefore every change I ask for a yes.'}
INSTRUCTOR_HELP = ('Here is what I can do for you:\nShow your classes and your next class.\nShow who is below 80 percent attendance or at the limit.\nShow your advisees with grades, fees and attendance flags.\n'
                   'Send an absence warning after your yes.\nAnswer questions about the rules in the Student Handbook.\nBefore every change I ask for a yes.')
SLIP_REPLY = 'Thank you. A staff member from Student Services will check your slip and reply here.'
PAUSED = 'While a staff member handles this conversation, the assistant is paused.'
BUSY = 'The assistant is busy now. Try again in a minute, or ask Student Services for help.'


def refusal_text(user, spec) -> str:
    """Says why a tool is not for this account. A staff member is told which unit handles it."""
    if user['role'] == 'staff' and spec is not None and spec.right:
        return f"That is not part of the work of {user['unit']}. Ask {OWNER[spec.right]}."
    if user['role'] == 'student':
        return 'I cannot do that for a student account. That work belongs to staff or instructors. I can help with your own rooms, documents, fees, timetable, grades, library books and the rules.'
    if user['role'] == 'instructor':
        return 'That is not part of the work of an instructor. I can show your classes, attendance and advisees, and send an absence warning after your yes.'
    return 'That is not part of the work of staff. It is a service for students or instructors.'


def help_text(user) -> str:
    if user['role'] == 'instructor':
        return INSTRUCTOR_HELP
    if user['role'] != 'staff':
        return HELP_TEXT['student']
    lines = ['Here is what I can do for you:']
    if can(user, 'payments'):
        lines += ['List the students who have not paid the tuition.', 'Send a fee reminder after your yes.', 'Record a payment after you checked a slip.']
    if can(user, 'requests'):
        lines.append('List the document requests that wait for a review.')
    if can(user, 'library'):
        lines.append('List the library loans that are overdue or due soon.')
    lines += ['Answer questions about the rules in the Student Handbook.', 'Before every change I ask for a yes.']
    return '\n'.join(lines)


def is_yes(text: str, tool: str) -> bool:
    """True only if every word agrees. A number, a question or any other word means that it is not a yes."""
    if not re.fullmatch(r"[a-z\s,.!]+", text.strip().lower()):
        return False
    words = re.findall(r'[a-z]+', text.lower())
    verbs, nouns = ACTION[tool]
    if not words or any(w not in YES_WORDS | POLITE | verbs | nouns for w in words):
        return False
    agrees = any(w in YES_WORDS | verbs for w in words) or 'do it' in ' '.join(words) or words == ['please', 'do']
    return agrees


def conversation(con, kind: str, user) -> sqlite3.Row:
    row = con.execute('SELECT * FROM conversations WHERE kind = ? AND user_id = ?', (kind, user['id'])).fetchone()
    if row:
        return row
    cid = con.execute('INSERT INTO conversations (kind, user_id, owner, created_at) VALUES (?,?,?,?)', (kind, user['id'], 'assistant', iso(now()))).lastrowid
    return con.execute('SELECT * FROM conversations WHERE id = ?', (cid,)).fetchone()


def add_message(con, conv_id: int, sender: str, name: str | None, body: str, *, file_id=None, trace=None, mode=None, data=None, channel='web') -> int:
    return con.execute(
        'INSERT INTO messages (conversation_id, sender, sender_name, body, file_id, trace, mode, data, created_at, channel) VALUES (?,?,?,?,?,?,?,?,?,?)',
        (conv_id, sender, name, body, file_id, json.dumps(trace) if trace else None, mode, json.dumps(data) if data else None, iso(now()), channel)).lastrowid


def message_json(con, r) -> dict:
    f = con.execute('SELECT id, name, mime FROM files WHERE id = ?', (r['file_id'],)).fetchone() if r['file_id'] else None
    at = parse(r['created_at'])
    data = json.loads(r['data']) if r['data'] else {}
    return {'id': r['id'], 'sender': r['sender'], 'sender_name': r['sender_name'], 'body': r['body'], 'at': r['created_at'], 'time': at.strftime('%H:%M'),
            'day': f'{at.strftime("%A")} {at.day} {at.strftime("%B")}', 'file': dict(f) if f else None, 'trace': json.loads(r['trace']) if r['trace'] else None,
            'mode': r['mode'], 'pending': bool(data.get('pending')), 'kind': data.get('kind'), 'source': data.get('source'), 'channel': r['channel']}


def thread(con, conv_id: int, after: int = 0) -> list[dict]:
    rows = con.execute('SELECT * FROM messages WHERE conversation_id = ? AND id > ? ORDER BY id', (conv_id, after)).fetchall()
    return [message_json(con, r) for r in rows]


def history(con, conv_id: int) -> list[dict]:
    rows = con.execute("SELECT sender, body, data FROM messages WHERE conversation_id = ? AND sender IN ('user','assistant') ORDER BY id DESC LIMIT 12", (conv_id,)).fetchall()
    return [{'sender': r['sender'], 'body': r['body'], 'data': json.loads(r['data']) if r['data'] else None} for r in reversed(rows)]


def brains() -> list:
    mode = settings.assistant_mode
    if mode == 'scripted':
        return [ScriptedBrain()]
    if mode == 'live':
        return [LiveBrain()]
    return [LiveBrain(), ScriptedBrain()] if settings.openrouter_api_key else [ScriptedBrain()]


def hand_slip_to_staff(con, conv, user, file_id: int) -> None:
    """A photo in the student chat is a payment slip. The assistant never reads it. A person decides."""
    with tx(con):
        con.execute("UPDATE conversations SET owner = 'waiting', reason = 'payment_slip', handed_at = ?, staff_id = NULL WHERE id = ?", (iso(now()), conv['id']))
        add_message(con, conv['id'], 'assistant', 'Assistant', SLIP_REPLY, mode='rule', data={'kind': 'handoff'}, trace=[
            T.step('Supervisor', 'Saw a photo in the chat and passed the chat to Student Services'),
            T.step('Request', 'Did not read the photo. A person checks every slip'),
            T.step('Audit', 'Logged the handoff with your student ID')])
        add_message(con, conv['id'], 'system', None, PAUSED)
        notify(con, user['id'], 'Payment slip received', 'A staff member is checking your slip. You get a message when it is done.', '/fees')
        audit(con, user, 'slip.received', f"conversation {conv['id']}", f'File {file_id}. Not read by the assistant')


async def take_turn(con, kind: str, user, text: str, file_id: int | None = None, channel: str = 'web') -> list[dict]:
    conv = conversation(con, kind, user)
    first = add_message(con, conv['id'], 'user', user['name'], text, file_id=file_id, channel=channel)
    conv = con.execute('SELECT * FROM conversations WHERE id = ?', (conv['id'],)).fetchone()
    if conv['owner'] != 'assistant':
        return thread(con, conv['id'], first - 1)  # a person owns the chat, so the assistant stays silent
    if file_id and kind == 'student_chat':
        hand_slip_to_staff(con, conv, user, file_id)
        return thread(con, conv['id'], first - 1)

    pending = con.execute("SELECT * FROM pending_actions WHERE conversation_id = ? AND status = 'waiting' ORDER BY id DESC LIMIT 1", (conv['id'],)).fetchone()
    if pending:
        if is_yes(text, pending['tool']):
            return await run_pending(con, conv, user, pending, first)
        con.execute("UPDATE pending_actions SET status = ? WHERE conversation_id = ? AND status = 'waiting'", ('declined' if NO.match(text) else 'dropped', conv['id']))
        if NO.match(text):
            add_message(con, conv['id'], 'assistant', 'Assistant', 'Nothing was changed.', mode='rule', trace=[T.step('Supervisor', 'You said no'), T.step('Audit', 'Wrote nothing')])
            return thread(con, conv['id'], first - 1)

    if HELP.match(text):
        add_message(con, conv['id'], 'assistant', 'Assistant', help_text(user), mode='rule', trace=[T.step('Supervisor', 'Answered a help request. No tool was needed')])
        return thread(con, conv['id'], first - 1)

    ctx = Context(user=dict(user), history=history(con, conv['id']), tools=T.tools_for(user))
    decision, used, note = None, None, None
    for b in brains():
        try:
            decision, used = await b.decide(ctx), b
            break
        except BrainUnavailable as e:
            note = str(e)
    if decision is None:
        add_message(con, conv['id'], 'assistant', 'Assistant', BUSY, mode='busy', data={'kind': 'busy'}, trace=[T.step('Supervisor', f'The model could not answer. {note}')])
        return thread(con, conv['id'], first - 1)

    trace_note = [T.step('Supervisor', f'The live model was not available ({note}). A scripted answer was used')] if used.mode == 'scripted' and note else []
    if used.mode == 'live':
        trace_note = [T.step('Supervisor', f'LangGraph supervisor, model {settings.openrouter_model}, chose the next step')]
    if isinstance(decision, Reply):
        if (decision.data or {}).get('expects') == 'people':
            steps = [T.step('Supervisor', 'Chose the Booking agent for a room request'), T.step('Booking', 'Asked for the group size. Changed nothing')]
        else:
            steps = [T.step('Supervisor', 'Answered in the chat. No tool was needed')]
        add_message(con, conv['id'], 'assistant', 'Assistant', decision.text, mode=used.mode, data=decision.data, trace=trace_note + steps)
        return thread(con, conv['id'], first - 1)

    assert isinstance(decision, ToolCall)
    spec = T.TOOLS.get(decision.name)
    if spec is None or not T.allowed(user, spec):
        with tx(con):
            audit(con, user, 'blocked.tool', decision.name, f"Role {user['role']}, unit {user['unit']}, cannot call this tool" if user['role'] == 'staff' else f"Role {user['role']} cannot call this tool")
        add_message(con, conv['id'], 'assistant', 'Assistant', refusal_text(user, spec), mode=used.mode, trace=trace_note + [
            T.step('Supervisor', 'Removed a tool that your role cannot use'), T.step('Audit', 'Logged the blocked call with your ID')])
        return thread(con, conv['id'], first - 1)
    outcome = spec.run(con, user, decision.args)
    data = dict(outcome.data or {})
    if outcome.pending:
        con.execute("UPDATE pending_actions SET status = 'dropped' WHERE conversation_id = ? AND status = 'waiting'", (conv['id'],))
        con.execute('INSERT INTO pending_actions (conversation_id, tool, args, summary, created_at) VALUES (?,?,?,?,?)',
                    (conv['id'], outcome.pending['tool'], json.dumps(outcome.pending['args']), outcome.text, iso(now())))
        data['pending'] = True
    add_message(con, conv['id'], 'assistant', 'Assistant', outcome.text, mode=used.mode, data=data or None, trace=trace_note + outcome.trace)
    return thread(con, conv['id'], first - 1)


async def run_pending(con, conv, user, pending, first: int) -> list[dict]:
    spec = T.TOOLS[pending['tool']]
    if not T.allowed(user, spec):  # the account may have changed since the question
        con.execute("UPDATE pending_actions SET status = 'dropped' WHERE id = ?", (pending['id'],))
        add_message(con, conv['id'], 'assistant', 'Assistant', refusal_text(user, spec), mode='rule', trace=[T.step('Supervisor', 'Your account may not do this. Nothing was changed')])
        return thread(con, conv['id'], first - 1)
    con.execute("UPDATE pending_actions SET status = 'done' WHERE id = ?", (pending['id'],))
    try:
        outcome = spec.apply(con, user, json.loads(pending['args']))
    except Exception:  # a failed write must never look like a success
        add_message(con, conv['id'], 'assistant', 'Assistant', 'Something went wrong and nothing was changed. Try again.', mode='rule',
                    trace=[T.step('Supervisor', 'The write failed and was rolled back')])
        return thread(con, conv['id'], first - 1)
    add_message(con, conv['id'], 'assistant', 'Assistant', outcome.text, mode='rule', data=outcome.data, trace=[T.step('Supervisor', 'You said yes')] + outcome.trace)
    return thread(con, conv['id'], first - 1)
