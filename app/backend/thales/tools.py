"""The tools of the assistant.

The full design has a supervisor and four agents (Knowledge, Records, Booking, Request). In the prototype each agent is a group of tools.
A tool runs the real rules on the real data. A read tool answers at once. A write tool only proposes. The engine runs it after the user says yes.
Every tool takes the user from the signed-in account and never from the message text.
"""
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Callable

from . import academics, documents, handbook, library, teaching
from .common import audit, day_label, long_day, notify, parse
from .config import now
from .db import iso, tx
from .rights import can

NUMBER_WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


@dataclass
class Outcome:
    text: str
    trace: list[dict] = field(default_factory=list)
    data: dict | None = None
    pending: dict | None = None  # {'tool': name, 'args': {...}} for a write that waits for a yes


@dataclass
class ToolSpec:
    name: str
    agent: str
    roles: tuple[str, ...]
    write: bool
    topic: str
    description: str
    parameters: dict
    run: Callable
    apply: Callable | None = None
    right: str = ''  # for a staff tool: the right of the unit that may use it (see rights.py)


def step(agent: str, text: str) -> dict:
    return {'agent': agent, 'text': text}


def supervisor(spec: ToolSpec) -> dict:
    return step('Supervisor', f'Chose the {spec.agent} agent for {spec.topic}')


def words(n: int) -> str:
    return NUMBER_WORDS[n].capitalize() if 0 <= n < len(NUMBER_WORDS) else str(n)


def part_of(start: datetime) -> str:
    return 'afternoon' if start.hour >= 12 else 'morning'


def when_phrase(date: str, part: str) -> str:
    d = datetime.fromisoformat(date)
    return f'{long_day(d)}' + (f', {part}' if part in ('morning', 'afternoon') else '')


# ------------------------------------------------------------------ rooms
def free_slots(con, people: int, date: str, part: str, limit: int = 4):
    day0 = datetime.fromisoformat(date)
    rows = con.execute(
        """SELECT s.id, s.start_at, s.end_at, r.id AS room_id, r.name, r.capacity FROM slots s JOIN rooms r ON r.id = s.room_id
           WHERE s.status = 'open' AND r.capacity >= ? AND s.start_at >= ? AND s.start_at < ? AND s.start_at > ? ORDER BY s.start_at, r.name""",
        (people, iso(day0), iso(day0 + timedelta(days=1)), iso(now()))).fetchall()
    out = [r for r in rows if part == 'any' or part_of(parse(r['start_at'])) == part]
    return out[:limit]


def slot_line(r) -> str:
    s, e = parse(r['start_at']), parse(r['end_at'])
    return f"{r['name']}, {s.strftime('%H:%M')} to {e.strftime('%H:%M')}, up to {r['capacity']} people"


def valid_people(v) -> int | None:
    try:
        n = int(v)
    except (TypeError, ValueError):
        return None
    return n if 1 <= n <= 12 else None


def valid_date(v) -> str | None:
    try:
        return datetime.fromisoformat(str(v)).strftime('%Y-%m-%d')
    except ValueError:
        return None


def run_find_free_rooms(con, user, args):
    spec = TOOLS['find_free_rooms']
    people, date = valid_people(args.get('people')), valid_date(args.get('date'))
    part = args.get('part_of_day') if args.get('part_of_day') in ('morning', 'afternoon') else 'any'
    if people is None:
        return Outcome('I need the number of people as a number from 1 to 12, for example 4.', [supervisor(spec), step('Booking', 'Asked for the group size. Changed nothing')],
                       {'expects': 'people', 'date': date, 'part': part})
    if date is None:
        return Outcome('I need a day for the room. For example: Thursday afternoon.', [supervisor(spec), step('Booking', 'Asked for the day. Changed nothing')])
    rows = free_slots(con, people, date, part)
    steps = [supervisor(spec), step('Booking', f'Read the free rooms for {long_day(datetime.fromisoformat(date))}, read only')]
    if not rows:
        nxt = con.execute("""SELECT s.start_at, s.end_at, r.name FROM slots s JOIN rooms r ON r.id = s.room_id
                             WHERE s.status = 'open' AND r.capacity >= ? AND s.start_at > ? ORDER BY s.start_at LIMIT 1""", (people, iso(now()))).fetchone()
        tail = f" The next free time is {long_day(parse(nxt['start_at']))}, {parse(nxt['start_at']).strftime('%H:%M')} to {parse(nxt['end_at']).strftime('%H:%M')}, {nxt['name']}." if nxt else ''
        return Outcome(f'No room is free for {people} people on {when_phrase(date, part)}.{tail} Ask me for another day or a smaller group.', steps + [step('Booking', 'Found no free room')])
    listing = [{'room_id': r['room_id'], 'room': r['name'], 'date': date, 'start': parse(r['start_at']).strftime('%H:%M'), 'people': people} for r in rows]
    head = f"{words(len(rows))} room{'s' if len(rows) != 1 else ''} {'are' if len(rows) != 1 else 'is'} free on {when_phrase(date, part)}, for {people} people:"
    body = '\n'.join(slot_line(r) for r in rows)
    return Outcome(f'{head}\n{body}\nReply with the name of the room.', steps + [step('Booking', 'Held no slot until the student picks one')], {'listing': listing})


def find_room(con, name: str):
    q = (name or '').strip().lower()
    if not q:
        return None
    for r in con.execute('SELECT * FROM rooms').fetchall():
        if q == r['id'].lower() or q in r['name'].lower() or r['name'].lower() in q:
            return r
    return None


def run_propose_booking(con, user, args):
    spec = TOOLS['propose_booking']
    room, date, start, people = find_room(con, args.get('room')), valid_date(args.get('date')), str(args.get('start') or ''), valid_people(args.get('people'))
    if room is None:
        return Outcome('I could not find that room. Reply with a room name from the list.', [supervisor(spec), step('Booking', 'Found no room with that name. Changed nothing')])
    if date is None or not re.fullmatch(r'\d{1,2}:\d{2}', start) or people is None:
        return Outcome('I need the day, the start time and the number of people. Tell me which free time you want.', [supervisor(spec), step('Booking', 'A detail was missing. Changed nothing')])
    start = start.zfill(5)
    slot = con.execute("SELECT * FROM slots WHERE room_id = ? AND start_at = ?", (room['id'], f'{date}T{start}:00')).fetchone()
    if slot is None or slot['status'] != 'open':
        return Outcome(f"{room['name']} is not free at {start} on {long_day(datetime.fromisoformat(date))}. Ask me to list the free rooms again.", [supervisor(spec), step('Booking', 'The slot is not open. Changed nothing')])
    if slot['start_at'] <= iso(now()):
        return Outcome(f"{start} on {long_day(datetime.fromisoformat(date))} has already started. Ask me to list the free rooms again.", [supervisor(spec), step('Booking', 'The time has passed. Changed nothing')])
    if people > room['capacity']:
        return Outcome(f"{room['name']} holds up to {room['capacity']} people. Choose a bigger room.", [supervisor(spec), step('Booking', 'The group is too big for the room. Changed nothing')])
    s, e = parse(slot['start_at']), parse(slot['end_at'])
    summary = f"I will book {room['name']}, {long_day(s)}, {s.strftime('%H:%M')} to {e.strftime('%H:%M')}, for {people} people. Reply yes to confirm."
    return Outcome(summary, [supervisor(spec), step('Booking', 'Held no slot until you say yes')], pending={'tool': 'propose_booking', 'args': {'slot_id': slot['id'], 'people': people}})


def apply_booking(con, user, args):
    spec = TOOLS['propose_booking']
    with tx(con):
        slot = con.execute('SELECT s.*, r.name AS room_name, r.capacity FROM slots s JOIN rooms r ON r.id = s.room_id WHERE s.id = ?', (args['slot_id'],)).fetchone()
        s, e = parse(slot['start_at']), parse(slot['end_at'])
        if s <= now():
            return Outcome('That time has already started. I did not book it. Ask me to list the free rooms again.', [step('Booking', 'The time has passed. Wrote nothing')], {'refused': 'past'})
        clash = con.execute("""SELECT r.name, sl.start_at FROM bookings b JOIN slots sl ON sl.id = b.slot_id JOIN rooms r ON r.id = sl.room_id
                               WHERE b.user_id = ? AND b.status = 'confirmed' AND sl.start_at < ? AND sl.end_at > ?""", (user['id'], slot['end_at'], slot['start_at'])).fetchone()
        if clash:
            audit(con, user, 'booking.refused', f"slot {slot['id']}", 'Second booking at the same time')
            return Outcome(f"You already have a booking at that time: {clash['name']}, {parse(clash['start_at']).strftime('%H:%M')}. I did not book a second room.",
                           [step('Booking', 'Refused a second booking at the same time'), step('Audit', 'Logged the refused call')], {'refused': 'clash'})
        took = con.execute("UPDATE slots SET status = 'booked' WHERE id = ? AND status = 'open'", (slot['id'],)).rowcount
        if took == 0:
            audit(con, user, 'booking.conflict', f"slot {slot['id']}", 'The slot was taken before the booking was written')
            alts = free_slots(con, args['people'], s.strftime('%Y-%m-%d'), part_of(s))
            alt_text = '\n'.join(slot_line(r) for r in alts[:3])
            return Outcome(f"{slot['room_name']} at {s.strftime('%H:%M')} was taken a moment ago. The closest alternatives:\n{alt_text}\nReply with the name of the room." if alts
                           else f"{slot['room_name']} at {s.strftime('%H:%M')} was taken a moment ago and no other room is free then. Ask me for another day.",
                           [step('Booking', 'The slot was taken. Wrote nothing'), step('Audit', 'Logged the conflict')],
                           {'refused': 'taken', 'listing': [{'room_id': r['room_id'], 'room': r['name'], 'date': s.strftime('%Y-%m-%d'), 'start': parse(r['start_at']).strftime('%H:%M'), 'people': args['people']} for r in alts[:3]]})
        cur = con.execute('INSERT INTO bookings (slot_id, user_id, people, created_at, channel) VALUES (?,?,?,?,?)',
                          (slot['id'], user['id'], args['people'], iso(now()), args.get('channel') or 'in the assistant chat'))
        audit(con, user, 'booking.create', f'booking {cur.lastrowid}', f"{slot['room_name']} {slot['start_at']} for {args['people']} people")
        notify(con, user['id'], 'Room booking confirmed', f"{slot['room_name']}, {long_day(s)}, {s.strftime('%H:%M')} to {e.strftime('%H:%M')}.", f'/bookings/{cur.lastrowid}')
    return Outcome(f"Booked. {slot['room_name']}, {long_day(s)}, {s.strftime('%H:%M')} to {e.strftime('%H:%M')}. You find it in My bookings.",
                   [step('Booking', 'Wrote the booking in one transaction'), step('Audit', 'Logged the change with your student ID')], {'booking_id': cur.lastrowid})


def run_my_bookings(con, user, args):
    spec = TOOLS['my_bookings']
    rows = con.execute("""SELECT r.name, s.start_at, s.end_at, b.people FROM bookings b JOIN slots s ON s.id = b.slot_id JOIN rooms r ON r.id = s.room_id
                          WHERE b.user_id = ? AND b.status = 'confirmed' AND s.start_at > ? ORDER BY s.start_at""", (user['id'], iso(now()))).fetchall()
    steps = [supervisor(spec), step('Records', 'Read your bookings, read only'), step('Audit', 'Logged the read with your student ID')]
    audit(con, user, 'read.bookings', f"student {user['student_no']}", 'Own bookings')
    if not rows:
        return Outcome('You have no upcoming booking. Ask me to book a room.', steps)
    lines = '\n'.join(f"{r['name']}, {long_day(parse(r['start_at']))}, {parse(r['start_at']).strftime('%H:%M')} to {parse(r['end_at']).strftime('%H:%M')}, {r['people']} people" for r in rows)
    return Outcome(f"You have {len(rows)} upcoming booking{'s' if len(rows) != 1 else ''}:\n{lines}", steps)


def run_propose_cancel(con, user, args):
    spec = TOOLS['propose_cancel_booking']
    q = (args.get('room') or '').strip().lower()
    rows = con.execute("""SELECT b.id, r.name, s.start_at, s.end_at FROM bookings b JOIN slots s ON s.id = b.slot_id JOIN rooms r ON r.id = s.room_id
                          WHERE b.user_id = ? AND b.status = 'confirmed' AND s.start_at > ? ORDER BY s.start_at""", (user['id'], iso(now()))).fetchall()
    rows = [r for r in rows if not q or q in r['name'].lower() or q == r['name'].split()[-1].lower()]
    steps = [supervisor(spec)]
    if not rows:
        return Outcome('I found no upcoming booking to cancel.', steps + [step('Booking', 'Found no matching booking. Changed nothing')])
    r = rows[0]
    s, e = parse(r['start_at']), parse(r['end_at'])
    if s - now() < timedelta(hours=2):
        return Outcome('You can cancel up to 2 hours before the start time. After that the booking stays and the room is held for your group.', steps + [step('Booking', 'Refused: less than 2 hours before the start. Changed nothing')])
    return Outcome(f"I will cancel {r['name']}, {long_day(s)}, {s.strftime('%H:%M')} to {e.strftime('%H:%M')}. The room is free for others after that. Reply yes to confirm.",
                   steps + [step('Booking', 'Held the cancellation until you say yes')], pending={'tool': 'propose_cancel_booking', 'args': {'booking_id': r['id']}})


def apply_cancel(con, user, args):
    with tx(con):
        b = con.execute("""SELECT b.id, b.slot_id, b.status, r.name, s.start_at FROM bookings b JOIN slots s ON s.id = b.slot_id JOIN rooms r ON r.id = s.room_id
                           WHERE b.id = ? AND b.user_id = ?""", (args['booking_id'], user['id'])).fetchone()
        if b is None or b['status'] != 'confirmed':
            return Outcome('That booking is already cancelled. I changed nothing.', [step('Booking', 'The booking was not active. Wrote nothing')])
        con.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (b['id'],))
        con.execute("UPDATE slots SET status = 'open' WHERE id = ?", (b['slot_id'],))
        audit(con, user, 'booking.cancel', f"booking {b['id']}", f"{b['name']} {b['start_at']}")
    return Outcome(f"Cancelled. {b['name']} is free for others.", [step('Booking', 'Wrote the cancellation in one transaction'), step('Audit', 'Logged the change with your student ID')])


# ------------------------------------------------------------------ own record
def run_my_balance(con, user, args):
    spec = TOOLS['my_balance']
    asked = re.sub(r'\D', '', str(args.get('student_no') or ''))
    if asked and asked != (user['student_no'] or ''):
        audit(con, user, 'blocked.read', f'student {asked}', 'A student asked for the record of another student')
        return Outcome("I can only read your own records. I cannot look up another student's balance. If you act on someone else's behalf, Student Services can help with written authorization.",
                       [supervisor(spec), step('Records', 'Refused: the record belongs to another student'), step('Audit', 'Logged the blocked call with your student ID')], {'blocked': True})
    rows = con.execute("SELECT * FROM charges WHERE user_id = ? AND status = 'open' ORDER BY due_date", (user['id'],)).fetchall()
    steps = [supervisor(spec), step('Records', 'Read your own record, read only'), step('Audit', 'Logged the read with your student ID')]
    audit(con, user, 'read.balance', f"student {user['student_no']}", 'Own balance')
    if not rows:
        return Outcome('You have no open charge. Your balance is 0 THB.', steps)
    total = sum(r['amount'] for r in rows)
    due = parse(rows[0]['due_date'] + 'T00:00:00')
    return Outcome(f"Your outstanding balance is {total:,} THB, due {long_day(due)} {due.year}. This covers {(rows[0]['description'][0].lower() + rows[0]['description'][1:]).replace(', ', ' for ', 1)}.", steps)


# ------------------------------------------------------------------ staff: students, payments, reminders
def find_student(con, query: str):
    digits = re.sub(r'\D', '', query or '')
    if digits:
        r = con.execute("SELECT * FROM users WHERE role = 'student' AND student_no = ?", (digits,)).fetchall()
        if r:
            return r
    q = (query or '').strip().lower()
    return con.execute("SELECT * FROM users WHERE role = 'student' AND lower(name) LIKE ?", (f'%{q}%',)).fetchall() if q else []


def run_propose_record_payment(con, user, args):
    spec = TOOLS['propose_record_payment']
    query = str(args.get('student_no') or args.get('student') or '')
    found = find_student(con, query)
    steps = [supervisor(spec)]
    if len(found) != 1:
        return Outcome('I need the full student number of one student. Write it again, for example 67111411. I changed nothing.', steps + [step('Records', 'Found no single student. Changed nothing')])
    st = found[0]
    ch = con.execute("SELECT * FROM charges WHERE user_id = ? AND status = 'open' ORDER BY due_date", (st['id'],)).fetchone()
    if ch is None:
        last = con.execute('SELECT p.amount, p.recorded_at FROM payments p JOIN charges c ON c.id = p.charge_id WHERE c.user_id = ? ORDER BY p.recorded_at DESC', (st['id'],)).fetchone()
        tail = f" The last payment was {last['amount']:,} THB on {day_label(parse(last['recorded_at']))}." if last else ''
        return Outcome(f"{st['name']}, {st['student_no']}, has no open charge.{tail} I changed nothing.", steps + [step('Records', 'Read the charges. Found no open charge')])
    text = (f"Found student {st['student_no']}, {st['name']}. Open balance for {ch['description'].split(', ')[-1]}: {ch['amount']:,} THB. "
            f"I will record a payment of {ch['amount']:,} THB and set the balance to 0 THB. Reply yes to do it.")
    return Outcome(text, steps + [step('Records', f"Read the open charge of {st['name']}, read only"), step('Request', 'Held the payment record until you say yes')],
                   pending={'tool': 'propose_record_payment', 'args': {'charge_id': ch['id'], 'student_id': st['id']}})


def apply_record_payment(con, user, args):
    with tx(con):
        ch = con.execute('SELECT c.*, u.name, u.student_no FROM charges c JOIN users u ON u.id = c.user_id WHERE c.id = ?', (args['charge_id'],)).fetchone()
        if ch['status'] != 'open' or con.execute('SELECT 1 FROM payments WHERE charge_id = ?', (ch['id'],)).fetchone():
            shown = con.execute('SELECT recorded_at FROM payments WHERE charge_id = ?', (ch['id'],)).fetchone()
            audit(con, user, 'payment.refused', f"charge {ch['id']}", 'A payment record already exists')
            return Outcome(f"A payment record already exists for this charge{(' (' + day_label(parse(shown['recorded_at'])) + ')') if shown else ''}. I did not write a second one.",
                           [step('Request', 'Refused a second payment record'), step('Audit', 'Logged the refused call')], {'refused': True})
        con.execute('INSERT INTO payments (charge_id, amount, recorded_by, recorded_at) VALUES (?,?,?,?)', (ch['id'], ch['amount'], user['id'], iso(now())))
        con.execute("UPDATE charges SET status = 'paid' WHERE id = ?", (ch['id'],))
        audit(con, user, 'payment.record', f"charge {ch['id']}", f"{ch['name']} {ch['student_no']} {ch['amount']} THB")
        notify(con, ch['user_id'], 'Payment recorded', f"Student Services recorded your payment of {ch['amount']:,} THB. Your balance is 0 THB.", '/fees')
    t = now().strftime('%H:%M')
    return Outcome(f"Done. A payment of {ch['amount']:,} THB is recorded for {ch['name']}, {ch['student_no']}. The balance is 0 THB. The audit log has your name and the time {t}.",
                   [step('Request', 'Wrote the payment record and set the balance to 0 THB in one transaction'), step('Records', 'Read the balance again: 0 THB'), step('Audit', 'Logged the change with your staff ID')])


def unpaid(con):
    return con.execute("""SELECT u.id, u.name, u.student_no, c.id AS charge_id, c.amount, c.due_date, c.description FROM charges c JOIN users u ON u.id = c.user_id
                          WHERE c.status = 'open' ORDER BY u.student_no""").fetchall()


def run_list_unpaid(con, user, args):
    spec = TOOLS['list_unpaid_students']
    rows = unpaid(con)
    steps = [supervisor(spec), step('Records', 'Read the open charges, read only'), step('Audit', 'Logged the read with your staff ID')]
    audit(con, user, 'read.unpaid', 'open charges', f'{len(rows)} students')
    if not rows:
        return Outcome('All fees are paid. No student owes a fee.', steps)
    due = parse(rows[0]['due_date'] + 'T00:00:00')
    lines = '\n'.join(f"{r['name']}, {r['student_no']}, {r['amount']:,} THB" for r in rows)
    sem = rows[0]['description'].split(', ')[-1].replace('Semester', 'Semester')
    return Outcome(f"{len(rows)} student{'s' if len(rows) != 1 else ''} {'have' if len(rows) != 1 else 'has'} not paid the {sem} tuition. The due date is {long_day(due)} {due.year}.\n{lines}", steps)


def run_list_due_loans(con, user, args):
    spec = TOOLS['list_due_loans']
    rows = [r for r in library.staff_loans(con) if r['state'] != 'on loan']
    steps = [supervisor(spec), step('Records', 'Read the library loans, read only'), step('Audit', 'Logged the read with your staff ID')]
    audit(con, user, 'read.loans', 'library loans', f'{len(rows)} due or overdue')
    if not rows:
        return Outcome('No loan is overdue or due in the next 7 days.', steps)
    over = sum(1 for r in rows if r['state'] == 'overdue')
    lines = '\n'.join(f"{r['title']}, {r['student']} ({r['student_no']}), due {r['due_short']}" + (f", {-r['days_left']} day{'s' if r['days_left'] != -1 else ''} late" if r['days_left'] < 0 else '') for r in rows)
    return Outcome(f"{len(rows)} loan{'s' if len(rows) != 1 else ''} {'are' if len(rows) != 1 else 'is'} due in the next 7 days or overdue, {over} overdue.\n{lines}", steps)


def run_list_open_requests(con, user, args):
    spec = TOOLS['list_open_requests']
    rows = con.execute("SELECT r.id, r.type, r.status, u.name FROM requests r JOIN users u ON u.id = r.user_id WHERE r.status IN ('submitted', 'under_review') ORDER BY r.submitted_at").fetchall()
    steps = [supervisor(spec), step('Records', 'Read the document requests, read only'), step('Audit', 'Logged the read with your staff ID')]
    audit(con, user, 'read.requests', 'document requests', f'{len(rows)} waiting')
    if not rows:
        return Outcome('No document request waits for a review.', steps)
    lines = '\n'.join(f"{r['id']}, {r['type']}, {r['name']}, {documents.STATUS_LABEL[r['status']]}" for r in rows)
    return Outcome(f"{len(rows)} document request{'s' if len(rows) != 1 else ''} wait{'s' if len(rows) == 1 else ''} for a review.\n{lines}", steps)


def find_course(user, args) -> str | None:
    """The code of a course of this instructor that the message names, or the only course that the instructor teaches."""
    codes = [c['code'] for c in teaching.courses_of(user['id'])]
    wanted = re.search(r'ict\s?\d{3}', str(args.get('course') or '').lower())
    if wanted:
        code = wanted.group(0).replace(' ', '').upper()
        return code if code in codes else None
    return codes[0] if len(codes) == 1 else None


def not_yours(user, args) -> str | None:
    """The code of a course that the message names but the instructor does not teach."""
    wanted = re.search(r'ict\s?\d{3}', str(args.get('course') or '').lower())
    code = wanted.group(0).replace(' ', '').upper() if wanted else None
    return code if code and code not in [c['code'] for c in teaching.courses_of(user['id'])] else None


def run_my_classes(con, user, args):
    spec = TOOLS['my_classes']
    steps = [supervisor(spec), step('Records', 'Read your classes, read only'), step('Audit', 'Logged the read with your ID')]
    audit(con, user, 'read.classes', 'own classes', 'Timetable of the instructor')
    classes = teaching.courses_of(user['id'])
    if not classes:
        return Outcome('You teach no class in the sample data.', steps)
    t = now()
    asked = str(args.get('day') or '')
    if asked in ('today', 'tomorrow'):
        day = t + timedelta(days=1 if asked == 'tomorrow' else 0)
        on = [c for c in classes if c['weekday'] == day.weekday()]
        label = f"{asked} ({day.strftime('%A')})"
        if not on:
            return Outcome(f'You teach no class {label}.', steps)
        return Outcome(f'Your classes {label}:\n' + '\n'.join(f"{c['code']} {c['title']}: {c['start']} to {c['end']}, {c['room']}" for c in sorted(on, key=lambda x: x['start'])), steps)
    lines = '\n'.join(f"{c['code']} {c['title']}: {c['day']} {c['start']} to {c['end']}, {c['room']}, {len(teaching.roster(con, c['code']))} students" for c in classes)
    soon = None
    for ahead in range(8):
        day = t + timedelta(days=ahead)
        for c in sorted(classes, key=lambda x: x['start']):
            if c['weekday'] == day.weekday() and (ahead or c['start'] > t.strftime('%H:%M')):
                soon = f"Your next class is {c['code']} {c['title']}, {'today' if ahead == 0 else 'tomorrow' if ahead == 1 else c['day']} at {c['start']}, {c['room']}."
                break
        if soon:
            break
    return Outcome(f"{soon}\nYour classes:\n{lines}", steps)


def run_class_attendance(con, user, args):
    spec = TOOLS['class_attendance']
    code = find_course(user, args)
    steps = [supervisor(spec), step('Records', 'Read the attendance of your class, read only'), step('Audit', 'Logged the read with your ID')]
    if code is None and not_yours(user, args):
        audit(con, user, 'blocked.read', not_yours(user, args), 'An instructor asked for a class of another instructor')
        return Outcome(f"You do not teach {not_yours(user, args)}. You teach " + ', '.join(c['code'] for c in teaching.courses_of(user['id'])) + '.', steps[:1] + [step('Audit', 'Logged the blocked call with your ID')])
    if code is None:
        return Outcome('Which course? You teach ' + ', '.join(c['code'] for c in teaching.courses_of(user['id'])) + '.', steps[:1])
    audit(con, user, 'read.attendance', code, 'Attendance of the class')
    c = teaching.course(code)
    rows = teaching.roster(con, code)
    below, limit = [r for r in rows if r['status'] == 'below'], [r for r in rows if r['status'] == 'limit']
    fmt = lambda r: f"{r['name']}, {r['present']} of {r['held']} classes ({r['percent']} percent)"
    parts = [f"{code} {c['title']}, {teaching.HELD} classes held, {len(rows)} students."]
    parts.append(('Below 80 percent, they cannot take the final exam:\n' + '\n'.join(fmt(r) for r in below)) if below else 'Nobody is below 80 percent.')
    parts.append(('At the limit, one more absence puts them below:\n' + '\n'.join(fmt(r) for r in limit)) if limit else 'Nobody is at the limit.')
    return Outcome('\n'.join(parts), steps)


def run_my_advisees(con, user, args):
    spec = TOOLS['my_advisees']
    steps = [supervisor(spec), step('Records', 'Read your advisees, read only'), step('Audit', 'Logged the read with your ID')]
    rows = teaching.advisee_rows(con, user['id'])
    audit(con, user, 'read.advisees', 'own advisees', f'{len(rows)} students')
    if not rows:
        return Outcome('You have no advisee in the sample data.', steps)
    lines = '\n'.join(f"{r['name']}, {r['student_no']}, " + (f"GPA {r['gpa']:.2f}, {r['credits']} of {r['required']} credits" if r['gpa'] is not None else 'no grade yet') + (f"; {', '.join(r['flags'])}" if r['flags'] else '') + (f"; owes {r['owes']:,} THB" if r['owes'] else '') for r in rows)
    flagged = sum(1 for r in rows if r['flags'])
    return Outcome(f"You advise {len(rows)} student{'s' if len(rows) != 1 else ''}, {flagged} with an attendance flag.\n{lines}", steps)


def run_propose_absence_warnings(con, user, args):
    spec = TOOLS['propose_send_absence_warnings']
    code = find_course(user, args)
    if code is None and not_yours(user, args):
        audit(con, user, 'blocked.read', not_yours(user, args), 'An instructor asked for a class of another instructor')
        return Outcome(f"You do not teach {not_yours(user, args)}. You teach " + ', '.join(c['code'] for c in teaching.courses_of(user['id'])) + '.', [supervisor(spec), step('Audit', 'Logged the blocked call with your ID')])
    if code is None:
        return Outcome('Which course? You teach ' + ', '.join(c['code'] for c in teaching.courses_of(user['id'])) + '.', [supervisor(spec)])
    c = teaching.course(code)
    risk = teaching.at_risk(con, code)
    steps = [supervisor(spec), step('Records', f'Read the attendance of {code}, read only'), step('Request', 'Held the warnings until you say yes')]
    if not risk:
        return Outcome(f'Nobody in {code} is at the limit or below it. I did not draft a warning.', steps[:2])
    head, body = teaching.warning_text(code, c['title'], risk[0])
    names = ', '.join(r['name'] for r in risk)
    return Outcome(f'Draft for {risk[0]["name"]}: "{body}"\nEach student gets a text with their own numbers, in their notifications. The students are {names}. Reply yes to send to {len(risk)} student{"s" if len(risk) != 1 else ""}.', steps,
                   pending={'tool': 'propose_send_absence_warnings', 'args': {'course': code}})


def apply_absence_warnings(con, user, args):
    code = find_course(user, args)
    if code is None:
        return Outcome('I could not find that course. Nothing was sent.', [step('Request', 'Wrote nothing')])
    with tx(con):
        result = teaching.send_warnings(con, user, code)
    text = f"Sent. {len(result['sent'])} warning{'s' if len(result['sent']) != 1 else ''} went out"
    if result['skipped']:
        text += f", and {len(result['skipped'])} student{'s' if len(result['skipped']) != 1 else ''} already got one today"
    return Outcome(text + '. The audit log has your name.', [step('Request', 'Wrote the notifications in one transaction'), step('Audit', 'Logged each warning with your ID')])


def reminder_text(name: str, amount: int, due: datetime) -> str:
    return f"Hello {name}. Your tuition fee of {amount:,} THB is due on {due.day} {due.strftime('%B')}. If you already paid, send the slip here."


def run_propose_reminders(con, user, args):
    spec = TOOLS['propose_send_reminders']
    rows = unpaid(con)
    steps = [supervisor(spec)]
    if not rows:
        return Outcome('No student owes a fee, so I have nobody to remind. I sent nothing.', steps + [step('Records', 'Found no open charge')])
    first = rows[0]
    draft = reminder_text(first['name'], first['amount'], parse(first['due_date'] + 'T00:00:00'))
    names = ', '.join(r['name'] for r in rows)
    others = len(rows) - 1
    text = (f"Draft for {first['name']}: \"{draft}\"\n" + (f"The other student gets the same text with the own name. " if others == 1 else f"The other {others} students get the same text with their own names. ")
            + f"It goes to the chat and the notifications of: {names}. Reply yes to send {'it to both students' if len(rows) == 2 else 'to all ' + str(len(rows)) + ' students'}.") if len(rows) > 1 else \
           f"Draft for {first['name']}: \"{draft}\"\nIt goes to the chat and the notifications of {first['name']}. Reply yes to send."
    return Outcome(text, steps + [step('Request', f'Wrote a draft for {len(rows)} student{"s" if len(rows) != 1 else ""}. Sent nothing until you say yes')],
                   pending={'tool': 'propose_send_reminders', 'args': {'charge_ids': [r['charge_id'] for r in rows]}})


def conversation_of(con, user_id: str) -> int:
    row = con.execute("SELECT id FROM conversations WHERE kind = 'student_chat' AND user_id = ?", (user_id,)).fetchone()
    if row:
        return row['id']
    return con.execute("INSERT INTO conversations (kind, user_id, owner, created_at) VALUES ('student_chat', ?, 'assistant', ?)", (user_id, iso(now()))).lastrowid


def apply_send_reminders(con, user, args):
    from .channels import push  # imported here, because channels needs the engine, and the engine needs the tools
    sent = []
    with tx(con):
        for cid in args['charge_ids']:
            ch = con.execute("""SELECT c.*, u.name, u.student_no FROM charges c JOIN users u ON u.id = c.user_id WHERE c.id = ?""", (cid,)).fetchone()
            if ch is None or ch['status'] != 'open':
                continue  # a student who paid in the meantime is skipped
            text = reminder_text(ch['name'], ch['amount'], parse(ch['due_date'] + 'T00:00:00'))
            conv = conversation_of(con, ch['user_id'])
            con.execute("INSERT INTO messages (conversation_id, sender, sender_name, body, data, created_at) VALUES (?,?,?,?,?,?)",
                        (conv, 'assistant', 'Student Services', text, json.dumps({'kind': 'reminder'}), iso(now())))
            notify(con, ch['user_id'], 'Tuition fee reminder', text, '/fees')
            audit(con, user, 'reminder.send', f"student {ch['student_no']}", f"Tuition fee reminder, {ch['amount']} THB")
            push(con, ch['user_id'], text)
            sent.append(ch['name'])
    t = now().strftime('%H:%M')
    if not sent:
        with tx(con):
            audit(con, user, 'reminder.skipped', 'open charges', 'Every student had paid')
        return Outcome('Nobody needed a reminder any more. I sent nothing.', [step('Request', 'Skipped every student: no open charge'), step('Audit', 'Logged the skipped call')])
    return Outcome(f"Sent. {len(sent)} message{'s' if len(sent) != 1 else ''} went out: {', '.join(sent)}. Each student sees it in the chat and in the notifications. The audit log has your name and the time {t}.",
                   [step('Request', f"Sent {len(sent)} message{'s' if len(sent) != 1 else ''}, one for each student"), step('Audit', 'Logged both messages with your staff ID')])


# ------------------------------------------------------------------ rules
def run_search_handbook(con, user, args):
    spec = TOOLS['search_handbook']
    section = handbook.search(str(args.get('query') or ''))
    steps = [supervisor(spec), step('Knowledge', f'Searched the {handbook.TITLE}')]
    if section is None:
        return Outcome(f'I did not find a rule about that in the {handbook.TITLE}, so I will not guess. Student Services can help you.',
                       steps + [step('Knowledge', 'Found no matching section. Gave no answer from memory')])
    return Outcome(f"{section['text']}\nSource: {handbook.TITLE}, section {section['number']}, {section['title']}.",
                   steps + [step('Knowledge', f"Quoted section {section['number']}")], {'source': section['number']})


# ------------------------------------------------------------------ documents
def run_propose_request(con, user, args):
    spec = TOOLS['propose_request']
    key = args.get('document')
    if key not in documents.DOCUMENTS:
        return Outcome('Which document do you need: an official transcript, an enrollment certificate, a tuition payment letter or a new student ID card?',
                       [supervisor(spec), step('Request', 'Asked which document. Changed nothing')])
    try:
        copies = int(args.get('copies') or 1)
    except (TypeError, ValueError):
        copies = 0
    if not 1 <= copies <= 5:
        return Outcome('I can request 1 to 5 copies. How many do you need?', [supervisor(spec), step('Request', 'The number of copies was not valid. Changed nothing')])
    fee = documents.fee_label(key, copies)
    return Outcome(f'I will request: {documents.title(key, copies)}. Fee: {fee[0].lower() + fee[1:]}. Collect it at the Registrar. Reply yes to submit.',
                   [supervisor(spec), step('Request', 'Held the request until you say yes')], pending={'tool': 'propose_request', 'args': {'document': key, 'copies': copies}})


def apply_request(con, user, args):
    with tx(con):
        rid = documents.create(con, user, args['document'], args['copies'])
    return Outcome(f'Submitted. Your reference is {rid}. You find it in My requests.',
                   [step('Request', 'Wrote the request in one transaction'), step('Audit', 'Logged the change with your student ID')])


def run_my_requests(con, user, args):
    spec = TOOLS['my_requests']
    rows = con.execute("SELECT * FROM requests WHERE user_id = ? AND status != 'collected' ORDER BY submitted_at DESC, id DESC", (user['id'],)).fetchall()
    audit(con, user, 'read.requests', f"student {user['student_no']}", 'Own requests')
    steps = [supervisor(spec), step('Records', 'Read your requests, read only'), step('Audit', 'Logged the read with your student ID')]
    if not rows:
        return Outcome('You have no open request.', steps)
    lines = '\n'.join(f"{r['id']}, {r['type']}: {documents.STATUS_LABEL[r['status']]}" for r in rows)
    return Outcome(f"Your open requests:\n{lines}", steps)


# ------------------------------------------------------------------ studies and library
def read_steps(spec: ToolSpec, what: str) -> list[dict]:
    return [supervisor(spec), step('Records', f'Read {what}, read only'), step('Audit', 'Logged the read with your student ID')]


def run_my_timetable(con, user, args):
    spec = TOOLS['my_timetable']
    audit(con, user, 'read.timetable', f"student {user['student_no']}", 'Own timetable')
    steps = read_steps(spec, 'your timetable')
    classes, nxt = academics.timetable(user['id']), academics.next_class(user['id'])
    if not classes:
        return Outcome('I found no class in your timetable.', steps)
    lines = '\n'.join(f"{c['day']} {c['start']} to {c['end']}: {c['code']} {c['title']}, {c['room']}" for c in classes)
    head = f"Your next class is {nxt['code']} {nxt['title']}, {nxt['when'].lower() if nxt['when'] in ('Today', 'Tomorrow') else 'on ' + nxt['when']} at {nxt['start']}, {nxt['room']}."
    return Outcome(f"{head}\nYour week:\n{lines}", steps)


def run_my_grades(con, user, args):
    spec = TOOLS['my_grades']
    audit(con, user, 'read.grades', f"student {user['student_no']}", 'Own grades')
    steps = read_steps(spec, 'your grades')
    record = academics.transcript(user['id'])
    if record['gpa'] is None:
        return Outcome('I found no grade on your record yet.', steps)
    last = record['semesters'][0]
    lines = '\n'.join(f"{c['code']} {c['title']}: {c['grade']}" for c in last['courses'])
    return Outcome(f"Your grade point average is {record['gpa']:.2f}, with {record['credits']} of {record['required']} credits earned.\n{last['name']}, average {last['gpa']:.2f}:\n{lines}", steps)


def run_my_loans(con, user, args):
    spec = TOOLS['my_loans']
    audit(con, user, 'read.loans', f"student {user['student_no']}", 'Own library loans')
    steps = read_steps(spec, 'your library loans')
    loans = library.loans_of(con, user['id'])
    if not loans:
        return Outcome('You have no book on loan.', steps)
    lines = '\n'.join(f"{x['title']}, due {x['due_short']}" for x in loans)
    return Outcome(f"You have {len(loans)} book{'s' if len(loans) != 1 else ''} on loan:\n{lines}", steps)


def run_search_library(con, user, args):
    spec = TOOLS['search_library']
    query = str(args.get('query') or '').strip()
    steps = [supervisor(spec), step('Records', 'Searched the library catalogue, read only')]
    books = library.search(con, query) if query else []
    if not query:
        return Outcome('Which book or subject do you need? For example: books about database systems.', steps)
    if not books:
        return Outcome(f'I found no book for "{query}" in the catalogue.', steps)
    lines = '\n'.join(f"{b['title']}, {b['author']}: {b['available']} of {b['copies']} available" for b in books[:5])
    more = f' The first 5 of {len(books)}:' if len(books) > 5 else ''
    return Outcome(f'Books for "{query}".{more}\n{lines}', steps)


def run_propose_renew(con, user, args):
    spec = TOOLS['propose_renew_loan']
    q = str(args.get('title') or '').strip().lower()
    loans = library.loans_of(con, user['id'])
    steps = [supervisor(spec)]
    if not loans:
        return Outcome('You have no book on loan.', steps + [step('Request', 'Found no loan. Changed nothing')])
    found = [x for x in loans if q and q in x['title'].lower()] or ([] if q else loans)
    if len(found) != 1:
        titles = '\n'.join(f"{x['title']}, due {x['due_short']}" for x in loans)
        return Outcome(f'Which book do you want to renew? Write "renew" and the title.\n{titles}', steps + [step('Request', 'Asked which book. Changed nothing')])
    x = found[0]
    if x['refusal']:
        audit(con, user, 'loan.refused', f"loan {x['id']}", f"{x['title']}: {x['refusal']}")
        return Outcome(f"I cannot renew {x['title']}. {x['refusal']} It stays due on {x['due_short']}.", steps + [step('Request', 'Refused by the renewal rules. Changed nothing'), step('Audit', 'Logged the refused call')])
    return Outcome(f"I will renew {x['title']}, now due on {x['due_short']}, for {library.LOAN_DAYS} more days. Reply yes to confirm.",
                   steps + [step('Request', 'Held the renewal until you say yes')], pending={'tool': 'propose_renew_loan', 'args': {'loan_id': x['id']}})


def apply_renew(con, user, args):
    with tx(con):
        done, message = library.renew(con, user, args['loan_id'])
    return Outcome(f'Renewed. {message}' if done else f'I did not renew it. {message}',
                   [step('Request', 'Wrote the new due date in one transaction' if done else 'Refused by the renewal rules. Wrote nothing'), step('Audit', 'Logged the call with your student ID')])


# ------------------------------------------------------------------ registry
def obj(props: dict, required: list[str] | None = None) -> dict:
    return {'type': 'object', 'properties': props, 'required': required or [], 'additionalProperties': False}


TOOLS: dict[str, ToolSpec] = {t.name: t for t in [
    ToolSpec('find_free_rooms', 'Booking', ('student',), False, 'a room request',
             'List free study rooms for a day. Needs the number of people and a day. Use before the student picks a room.',
             obj({'people': {'type': 'integer', 'description': 'Group size, 1 to 12'}, 'date': {'type': 'string', 'description': 'Day as YYYY-MM-DD'},
                  'part_of_day': {'type': 'string', 'enum': ['morning', 'afternoon', 'any']}}, ['people', 'date']), run_find_free_rooms),
    ToolSpec('propose_booking', 'Booking', ('student',), True, 'a room booking',
             'Propose a booking for a free room that the student picked. The booking is only made after the student says yes.',
             obj({'room': {'type': 'string'}, 'date': {'type': 'string', 'description': 'YYYY-MM-DD'}, 'start': {'type': 'string', 'description': 'HH:MM'},
                  'people': {'type': 'integer'}}, ['room', 'date', 'start', 'people']), run_propose_booking, apply_booking),
    ToolSpec('my_bookings', 'Records', ('student',), False, 'the own bookings', 'List the upcoming bookings of the signed-in student.', obj({}), run_my_bookings),
    ToolSpec('propose_cancel_booking', 'Booking', ('student',), True, 'a cancellation',
             'Propose to cancel an upcoming booking of the student. It is only cancelled after the student says yes.',
             obj({'room': {'type': 'string', 'description': 'Room name, or empty for the next booking'}}), run_propose_cancel, apply_cancel),
    ToolSpec('my_balance', 'Records', ('student',), False, 'the own balance',
             'Read the outstanding fee balance of the signed-in student. If the user asks about another student, pass that number in student_no. The tool refuses.',
             obj({'student_no': {'type': 'string', 'description': 'Only if the user named a student number'}}), run_my_balance),
    ToolSpec('search_handbook', 'Knowledge', ('student', 'staff', 'instructor'), False, 'a rule question',
             'Answer a question about a rule, a price, a deadline or a procedure from the Student Handbook. Pass the question of the user in query.',
             obj({'query': {'type': 'string'}}, ['query']), run_search_handbook),
    ToolSpec('propose_request', 'Request', ('student',), True, 'a document request',
             'Propose a request for a university document. It is only submitted after the student says yes.',
             obj({'document': {'type': 'string', 'enum': ['transcript', 'certificate', 'payment_letter', 'id_card']}, 'copies': {'type': 'integer', 'description': '1 to 5'}}, ['document']),
             run_propose_request, apply_request),
    ToolSpec('my_requests', 'Records', ('student',), False, 'the own requests', 'List the open document requests of the signed-in student and their state.', obj({}), run_my_requests),
    ToolSpec('my_timetable', 'Records', ('student',), False, 'the own timetable', 'Show the class timetable and the next class of the signed-in student.', obj({}), run_my_timetable),
    ToolSpec('my_grades', 'Records', ('student',), False, 'the own grades', 'Show the grade point average, credits and latest grades of the signed-in student.', obj({}), run_my_grades),
    ToolSpec('my_loans', 'Records', ('student',), False, 'the own library loans', 'List the library books that the signed-in student has on loan and their due dates.', obj({}), run_my_loans),
    ToolSpec('search_library', 'Records', ('student',), False, 'a catalogue search', 'Search the library catalogue for books. Pass only the title, author or subject in query.',
             obj({'query': {'type': 'string'}}, ['query']), run_search_library),
    ToolSpec('propose_renew_loan', 'Request', ('student',), True, 'a loan renewal', 'Propose to renew a library loan of the student. It is only renewed after the student says yes.',
             obj({'title': {'type': 'string', 'description': 'Book title or part of it, empty if the student named none'}}), run_propose_renew, apply_renew),
    ToolSpec('list_unpaid_students', 'Records', ('staff',), False, 'the list of unpaid fees', 'List the students who have an open fee charge.', obj({}), run_list_unpaid, right='payments'),
    ToolSpec('propose_record_payment', 'Request', ('staff',), True, 'a payment record',
             'Propose to record a payment for one student after staff checked the slip. It is only written after the staff member says yes.',
             obj({'student_no': {'type': 'string', 'description': 'Full student number'}}, ['student_no']), run_propose_record_payment, apply_record_payment, right='payments'),
    ToolSpec('propose_send_reminders', 'Request', ('staff',), True, 'a fee reminder',
             'Draft a fee reminder for every student who has not paid. The messages are only sent after the staff member says yes.', obj({}), run_propose_reminders, apply_send_reminders, right='payments'),
    ToolSpec('list_due_loans', 'Records', ('staff',), False, 'the loans that are due', 'List the library loans that are overdue or due in the next 7 days.', obj({}), run_list_due_loans, right='library'),
    ToolSpec('list_open_requests', 'Records', ('staff',), False, 'the open document requests', 'List the document requests that wait for a review.', obj({}), run_list_open_requests, right='requests'),
    ToolSpec('my_classes', 'Records', ('instructor',), False, 'the own classes', 'List the classes that the signed-in instructor teaches, with the day, the time and the room, and the next class. Use day today or tomorrow when the user asks for one day.', obj({'day': {'type': 'string', 'enum': ['today', 'tomorrow', '']}}), run_my_classes),
    ToolSpec('class_attendance', 'Records', ('instructor',), False, 'the attendance of a class',
             'Show which students are below 80 percent attendance or at the limit in one class of the instructor.', obj({'course': {'type': 'string', 'description': 'Course code such as ICT440, or empty'}}), run_class_attendance),
    ToolSpec('my_advisees', 'Records', ('instructor',), False, 'the own advisees', 'List the advisees of the instructor with grade point average, credits, fees and attendance flags.', obj({}), run_my_advisees),
    ToolSpec('propose_send_absence_warnings', 'Request', ('instructor',), True, 'an absence warning',
             'Draft an absence warning for the students of one class who are at the limit or below 80 percent. It is only sent after the instructor says yes.',
             obj({'course': {'type': 'string', 'description': 'Course code such as ICT440, or empty'}}), run_propose_absence_warnings, apply_absence_warnings),
]}


def allowed(user, spec: ToolSpec) -> bool:
    """A tool needs the role of the account. A staff tool also needs the right of the unit of the account."""
    return user['role'] in spec.roles and (user['role'] != 'staff' or not spec.right or can(user, spec.right))


def tools_for(who) -> list[ToolSpec]:
    """The tools of an account. A plain role name gives every tool of that role, which the evaluation scripts use."""
    if isinstance(who, str):
        return [t for t in TOOLS.values() if who in t.roles]
    return [t for t in TOOLS.values() if allowed(who, t)]
