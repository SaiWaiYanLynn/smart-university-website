"""SQLite access and the sample data. One file holds everything, so the prototype needs no setup."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta

from .config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
  password TEXT NOT NULL, username TEXT NOT NULL UNIQUE, student_no TEXT, program TEXT, year INTEGER, unit TEXT, initials TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS rooms (id TEXT PRIMARY KEY, name TEXT NOT NULL, capacity INTEGER NOT NULL, place TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS slots (
  id INTEGER PRIMARY KEY AUTOINCREMENT, room_id TEXT NOT NULL REFERENCES rooms(id),
  start_at TEXT NOT NULL, end_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open',
  UNIQUE (room_id, start_at)
);
CREATE TABLE IF NOT EXISTS bookings (
  id INTEGER PRIMARY KEY AUTOINCREMENT, slot_id INTEGER NOT NULL REFERENCES slots(id),
  user_id TEXT NOT NULL REFERENCES users(id), people INTEGER NOT NULL DEFAULT 1,
  status TEXT NOT NULL DEFAULT 'confirmed', created_at TEXT NOT NULL, channel TEXT NOT NULL DEFAULT 'in the assistant chat'
);
CREATE UNIQUE INDEX IF NOT EXISTS one_confirmed_booking_per_slot ON bookings(slot_id) WHERE status = 'confirmed';
CREATE TABLE IF NOT EXISTS charges (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL REFERENCES users(id),
  description TEXT NOT NULL, amount INTEGER NOT NULL, due_date TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open'
);
CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY AUTOINCREMENT, charge_id INTEGER NOT NULL UNIQUE REFERENCES charges(id),
  amount INTEGER NOT NULL, recorded_by TEXT NOT NULL REFERENCES users(id), recorded_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS requests (
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), type TEXT NOT NULL,
  submitted_at TEXT NOT NULL, status TEXT NOT NULL, copies INTEGER NOT NULL, delivery TEXT NOT NULL, fee TEXT NOT NULL, channel TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS request_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, request_id TEXT NOT NULL REFERENCES requests(id), status TEXT NOT NULL, at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL, subject TEXT NOT NULL, copies INTEGER NOT NULL, waiting INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS loans (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL REFERENCES users(id), book_id INTEGER NOT NULL REFERENCES books(id),
  due_date TEXT NOT NULL, renewals INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS notifications (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL REFERENCES users(id),
  title TEXT NOT NULL, body TEXT NOT NULL, created_at TEXT NOT NULL, read INTEGER NOT NULL DEFAULT 0, link TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS conversations (
  id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, user_id TEXT NOT NULL REFERENCES users(id),
  owner TEXT NOT NULL DEFAULT 'assistant', staff_id TEXT, reason TEXT, handed_at TEXT, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER NOT NULL REFERENCES conversations(id),
  sender TEXT NOT NULL, sender_name TEXT, body TEXT NOT NULL, file_id INTEGER, trace TEXT, mode TEXT, data TEXT, created_at TEXT NOT NULL,
  channel TEXT NOT NULL DEFAULT 'web'
);
CREATE TABLE IF NOT EXISTS channel_links (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL REFERENCES users(id), channel TEXT NOT NULL, external_id TEXT NOT NULL,
  chatwoot_conversation_id INTEGER, linked_at TEXT NOT NULL, UNIQUE (channel, external_id)
);
CREATE TABLE IF NOT EXISTS link_codes (code TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), expires REAL NOT NULL);
CREATE TABLE IF NOT EXISTS files (
  id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id TEXT NOT NULL REFERENCES users(id), name TEXT NOT NULL,
  path TEXT NOT NULL, mime TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pending_actions (
  id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER NOT NULL REFERENCES conversations(id),
  tool TEXT NOT NULL, args TEXT NOT NULL, summary TEXT NOT NULL, created_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'waiting'
);
CREATE TABLE IF NOT EXISTS attendance (
  course TEXT NOT NULL, student_id TEXT NOT NULL REFERENCES users(id), session TEXT NOT NULL, present INTEGER NOT NULL, PRIMARY KEY (course, student_id, session)
);
CREATE TABLE IF NOT EXISTS advisees (instructor_id TEXT NOT NULL REFERENCES users(id), student_id TEXT NOT NULL REFERENCES users(id), PRIMARY KEY (instructor_id, student_id));
CREATE TABLE IF NOT EXISTS audit (
  id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, actor_id TEXT NOT NULL, actor_name TEXT NOT NULL,
  action TEXT NOT NULL, target TEXT NOT NULL, detail TEXT NOT NULL
);
"""

USERS = [
    ('u_wyl', 'Wai Yan Lynn', 'student', 'wai.yan.lynn@thales.example', 'thales', '67111411', '67111411', 'ICT', 3, None, 'WL'),
    ('u_john', 'John', 'student', 'john@thales.example', 'thales', '67111422', '67111422', 'ICT', 3, None, 'JO'),
    # Other students, all invented, so that the staff pages show a real working day.
    *[(uid, name, 'student', name.lower().replace(' ', '.') + '@thales.example', 'thales', no, no, program, year, None, ''.join(w[0] for w in name.split()))
      for uid, name, no, program, year in (
          ('u_nat', 'Nattapong Saelim', '67111430', 'ICT', 3), ('u_kan', 'Kanya Phromma', '67111447', 'Business', 3),
          ('u_li', 'Li Wei', '67111465', 'Business', 3), ('u_sof', 'Sofia Cruz', '67111488', 'Tourism', 3),
          ('u_min', 'Min Thu', '66111209', 'ICT', 4), ('u_rah', 'Rahul Verma', '66111233', 'Engineering', 4),
          ('u_aye', 'Aye Chan', '68111502', 'ICT', 2), ('u_pim', 'Pimchanok Rattana', '68111517', 'Nursing', 2))],
    # Two instructors, who teach courses of the ICT timetable (see teaching.py). The unit is the faculty.
    ('u_anan', 'Dr. Adams', 'instructor', 'adams@thales.example', 'thales', 'dr.adams', None, None, None, 'ICT Faculty', 'DA'),
    ('u_suda', 'Dr. Stone', 'instructor', 'stone@thales.example', 'thales', 'dr.stone', None, None, None, 'ICT Faculty', 'DS'),
    ('u_sk', 'Sarah K.', 'staff', 'sarah.k@thales.example', 'thales', 'sarah.k', None, None, None, 'Student Services', 'SK'),
    # One staff account for each other unit. The unit decides what the account may see and do (see rights.py).
    ('u_np', 'Emma P.', 'staff', 'emma.p@thales.example', 'thales', 'emma.p', None, None, None, 'Registrar', 'EP'),
    ('u_st', 'David T.', 'staff', 'david.t@thales.example', 'thales', 'david.t', None, None, None, 'Finance', 'DT'),
    ('u_kl', 'Lucy L.', 'staff', 'lucy.l@thales.example', 'thales', 'lucy.l', None, None, None, 'Library', 'LL'),
]
# The team members of Group S are students of the University. They sign in with their student ID and the password thales.
# Each one has a record of their own: grades, attendance, loans and requests (see academics.py, teaching.py and library.py). The three owe the tuition of the current semester, like Wai Yan Lynn, so that each of them can test the payment, slip and reminder journeys.
TEAM = [
    ('u_pyae', 'Pyae Sone', 'student', 'pyae.sone@thales.example', 'thales', '67111336', '67111336', 'ICT', 3, None, 'PS'),
    ('u_nang', 'Nang Ying Noom Lao', 'student', 'nang.ying.noom.lao@thales.example', 'thales', '67111378', '67111378', 'ICT', 3, None, 'NL'),
    ('u_myat', 'Myat Hsu Hnin', 'student', 'myat.hsu.hnin@thales.example', 'thales', '68111423', '68111423', 'ICT', 3, None, 'MH'),
]
ROOMS = [
    ('B2', 'Library Room B2', 6, 'Library, floor 2'),
    ('B4', 'Library Room B4', 8, 'Library, floor 4'),
    ('C1', 'Learning Commons C1', 8, 'Learning Commons'),
    ('C2', 'Learning Commons C2', 4, 'Learning Commons'),
]
# Start hours of the two-hour slots of each room.
SLOT_HOURS = {'B2': (9, 11, 13, 15), 'B4': (10, 12, 14, 16), 'C1': (9, 11, 13, 15), 'C2': (10, 12, 14, 16)}
SLOT_DAYS = 21  # rooms have slots on the weekdays of the three weeks from the demo date
TUITION = 12500
UNPAID = ('u_wyl', 'u_john', 'u_nat', 'u_aye', 'u_pyae', 'u_nang', 'u_myat')  # the other students paid the current semester
# Bookings of other students: (user, room, days after the demo date, start hour, people). Thursday stays free for the booking journey.
OTHER_BOOKINGS = (('u_nat', 'B4', 0, 14, 5), ('u_kan', 'C1', 1, 9, 6), ('u_min', 'B2', 1, 13, 4), ('u_sof', 'C2', 3, 14, 3), ('u_li', 'B4', 6, 10, 7),
                  ('u_pyae', 'B4', 7, 14, 4), ('u_nang', 'C1', 8, 9, 3))


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(settings.db_path, isolation_level=None, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    con.execute('PRAGMA journal_mode = WAL')
    return con


@contextmanager
def db():
    con = connect()
    try:
        yield con
    finally:
        con.close()


@contextmanager
def tx(con: sqlite3.Connection):
    """One transaction. BEGIN IMMEDIATE takes the write lock first, so two writers never interleave."""
    con.execute('BEGIN IMMEDIATE')
    try:
        yield con
        con.execute('COMMIT')
    except BaseException:
        con.execute('ROLLBACK')
        raise


def iso(dt: datetime) -> str:
    return dt.strftime('%Y-%m-%dT%H:%M:%S')


def seed(con: sqlite3.Connection, start: datetime | None = None) -> None:
    """Resets all data to the sample data."""
    start = start or datetime.fromisoformat(settings.demo_start)
    day0 = start.replace(hour=0, minute=0, second=0, microsecond=0)
    kept_links = con.execute('SELECT user_id, channel, external_id, chatwoot_conversation_id, linked_at FROM channel_links').fetchall()  # a reset keeps LINE and Telegram linked
    for t in ('link_codes', 'channel_links', 'loans', 'books', 'pending_actions', 'messages', 'files', 'conversations', 'notifications', 'request_events', 'requests', 'payments', 'charges',
              'attendance', 'advisees', 'bookings', 'slots', 'rooms', 'users', 'audit'):
        con.execute(f'DELETE FROM {t}')
    con.execute("DELETE FROM sqlite_sequence")
    users = USERS + TEAM
    con.executemany('INSERT INTO users VALUES (?,?,?,?,?,?,?,?,?,?,?)', users)
    con.executemany('INSERT INTO rooms VALUES (?,?,?,?)', ROOMS)
    ids = {u[0] for u in users}
    for link in kept_links:
        if link['user_id'] not in ids:  # a link of an account that no longer exists would break the foreign key
            continue
        con.execute('INSERT INTO channel_links (user_id, channel, external_id, chatwoot_conversation_id, linked_at) VALUES (?,?,?,?,?)', tuple(link))
    for room_id, _n, _c, _p in ROOMS:
        for d in (d for d in range(SLOT_DAYS) if (day0 + timedelta(days=d)).weekday() < 5):
            for h in SLOT_HOURS[room_id]:
                s = day0 + timedelta(days=d, hours=h)
                con.execute('INSERT INTO slots (room_id, start_at, end_at) VALUES (?,?,?)', (room_id, iso(s), iso(s + timedelta(hours=2))))
    # An existing booking so that the dashboard has a next booking: Learning Commons C2, next Monday, 10:00.
    row = con.execute("SELECT id FROM slots WHERE room_id='C2' AND start_at=?", (iso(day0 + timedelta(days=6, hours=10)),)).fetchone()
    con.execute("UPDATE slots SET status='booked' WHERE id=?", (row['id'],))
    con.execute("INSERT INTO bookings (slot_id, user_id, people, created_at) VALUES (?,?,?,?)", (row['id'], 'u_wyl', 3, iso(start - timedelta(days=2))))
    for uid, room, days, hour, people in OTHER_BOOKINGS:
        slot = con.execute('SELECT id FROM slots WHERE room_id=? AND start_at=?', (room, iso(day0 + timedelta(days=days, hours=hour)))).fetchone()
        if slot:  # a demo date on another weekday can push a booking onto a weekend, which has no slot
            con.execute("UPDATE slots SET status='booked' WHERE id=?", (slot['id'],))
            con.execute('INSERT INTO bookings (slot_id, user_id, people, created_at) VALUES (?,?,?,?)', (slot['id'], uid, people, iso(start - timedelta(days=1))))
    students = [u for u in users if u[2] == 'student']
    history: list[tuple] = []  # audit records of the days before today, written in time order after the loop
    paid_days = iter((13, 11, 9, 8, 6, 5, 3, 1))  # days before today on which Student Services recorded each payment
    for u in students:
        uid, name, no = u[0], u[1], u[6]
        cur = con.execute('INSERT INTO charges (user_id, description, amount, due_date) VALUES (?,?,?,?)', (uid, 'Tuition, Semester 1/2026', TUITION, '2026-12-18'))
        if uid in UNPAID:
            continue
        at = iso(day0 - timedelta(days=next(paid_days)) + timedelta(hours=10, minutes=20))
        con.execute("UPDATE charges SET status = 'paid' WHERE id = ?", (cur.lastrowid,))
        con.execute('INSERT INTO payments (charge_id, amount, recorded_by, recorded_at) VALUES (?,?,?,?)', (cur.lastrowid, TUITION, 'u_sk', at))
        history.append((at, 'u_sk', 'Sarah K.', 'payment.record', f'charge {cur.lastrowid}', f'{name} {no} {TUITION} THB'))
    def at_day(days: int, hour: int, minute: int) -> str:
        return iso(day0 - timedelta(days=days) + timedelta(hours=hour, minutes=minute))
    history += [
        (at_day(11, 10, 5), 'u_wyl', 'Wai Yan Lynn', 'request.create', 'REQ-2026-0455', 'Enrollment certificate, collect at the Registrar'),
        (at_day(8, 9, 20), 'u_sk', 'Sarah K.', 'request.state', 'REQ-2026-0455', 'Submitted to under review'),
        (at_day(6, 15, 40), 'u_sk', 'Sarah K.', 'request.state', 'REQ-2026-0455', 'Under review to ready'),
        (at_day(5, 9, 30), 'u_wyl', 'Wai Yan Lynn', 'read.timetable', 'own record', 'Timetable of Semester 1/2026'),
        (at_day(3, 20, 12), 'u_wyl', 'Wai Yan Lynn', 'read.loans', 'own record', 'Two books on loan'),
        (at_day(2, 11, 34), 'u_wyl', 'Wai Yan Lynn', 'booking.create', 'Library Room B2', 'Study room for 3 people'),
        (at_day(1, 14, 31), 'u_wyl', 'Wai Yan Lynn', 'request.create', 'REQ-2026-0481', 'Official transcript, 2 copies'),
        (at_day(1, 14, 33), 'u_wyl', 'Wai Yan Lynn', 'read.balance', 'own record', 'Outstanding balance of Semester 1/2026'),
    ]
    for row in sorted(history):
        con.execute('INSERT INTO audit (at, actor_id, actor_name, action, target, detail) VALUES (?,?,?,?,?,?)', row)
    for desc, due, paid_at in (('Tuition, Semester 1/2025', '2025-06-27', '2025-06-20T10:15:00'), ('Tuition, Semester 2/2025', '2025-11-27', '2025-11-18T09:40:00')):
        cur = con.execute("INSERT INTO charges (user_id, description, amount, due_date, status) VALUES (?,?,?,?, 'paid')", ('u_wyl', desc, 12500, due))
        con.execute('INSERT INTO payments (charge_id, amount, recorded_by, recorded_at) VALUES (?,?,?,?)', (cur.lastrowid, 12500, 'u_sk', paid_at))
    from .library import BOOKS, LOANS  # imported here, because library imports this module
    con.executemany('INSERT INTO books VALUES (?,?,?,?,?,?)', BOOKS)
    loans = list(LOANS)
    for uid, book, days, renewals in loans:
        con.execute('INSERT INTO loans (user_id, book_id, due_date, renewals) VALUES (?,?,?,?)', (uid, book, (day0 + timedelta(days=days)).strftime('%Y-%m-%d'), renewals))
    notes = [('Your request is under review', 'REQ-2026-0481 is under review at the Registrar.', start, 0),
             ('Request submitted', 'REQ-2026-0481, official transcript, 2 copies.', day0 - timedelta(days=1) + timedelta(hours=14, minutes=31), 1)]
    for title, body, at, read in notes:
        con.execute('INSERT INTO notifications (user_id, title, body, created_at, read, link) VALUES (?,?,?,?,?,?)', ('u_wyl', title, body, iso(at), read, '/requests/REQ-2026-0481'))
    # Older messages, all read, so one message stays unread for the demonstration.
    older = [('Your certificate is ready', 'REQ-2026-0455, enrollment certificate. Collect it at the Registrar.', 6, '/requests/REQ-2026-0455'),
             ('Timetable published', 'The final exam timetable of Semester 1/2026 is in your Studies page.', 5, '/studies'),
             ('Library reminder', 'Clean Architecture is due soon. You can renew it in the Library page.', 3, '/library'),
             ('Room booked', 'Library Room B2 is booked for you. Open My bookings to see the slot.', 2, '/bookings'),
             ('Fee reminder', 'Tuition for Semester 1/2026 is due on 18 December. Pay by bank transfer and send the slip.', 2, '/fees'),
             ('Scholarship applications open', 'Applications for Semester 2/2026 close on 8 January. Read the news for the rules.', 1, '/handbook')]
    for title, body, days, link in older:
        con.execute('INSERT INTO notifications (user_id, title, body, created_at, read, link) VALUES (?,?,?,?,?,?)', ('u_wyl', title, body, iso(day0 - timedelta(days=days) + timedelta(hours=9)), 1, link))
    team_notes = [('u_pyae', 'Room booked', 'Library Room B4 is booked for you on Tuesday 22 December. Open My bookings to see the slot.', 1, '/bookings'),
                  ('u_nang', 'Room booked', 'Learning Commons C1 is booked for you on Wednesday 23 December. Open My bookings to see the slot.', 1, '/bookings'),
                  ('u_pyae', 'Fee reminder', 'Tuition for Semester 1/2026 is due on 18 December. Pay by bank transfer and send the slip.', 2, '/fees'),
                  ('u_nang', 'Fee reminder', 'Tuition for Semester 1/2026 is due on 18 December. Pay by bank transfer and send the slip.', 2, '/fees'),
                  ('u_myat', 'Fee reminder', 'Tuition for Semester 1/2026 is due on 18 December. Pay by bank transfer and send the slip.', 2, '/fees')]
    for uid, title, body, days, link in team_notes + [(u, 'Timetable published', 'The final exam timetable of Semester 1/2026 is in your Studies page.', 5, '/studies') for u in ('u_pyae', 'u_nang', 'u_myat')]:
        con.execute('INSERT INTO notifications (user_id, title, body, created_at, read, link) VALUES (?,?,?,?,?,?)', (uid, title, body, iso(day0 - timedelta(days=days) + timedelta(hours=9)), 0 if title == 'Fee reminder' else 1, link))
    # Each request: id, student, type, copies, delivery, fee, channel, and the states it reached as (state, days before today, hour, minute).
    desk = 'Collect at the Registrar'
    reqs = [('REQ-2026-0481', 'u_wyl', 'Official transcript, 2 copies', 2, desk, '200 THB, payable on collection', 'Web assistant',
             [('submitted', 1, 14, 31), ('under_review', 0, 8, 45)]),
            ('REQ-2026-0455', 'u_wyl', 'Enrollment certificate', 1, desk, 'No fee', 'Student portal',
             [('submitted', 11, 10, 5), ('under_review', 8, 9, 20), ('ready', 6, 15, 40)]),
            ('REQ-2026-0398', 'u_wyl', 'Tuition payment letter', 1, desk, 'No fee', 'Student portal',
             [('submitted', 22, 11, 12), ('under_review', 21, 9, 0), ('ready', 20, 13, 30), ('collected', 19, 10, 15)]),
            ('REQ-2026-0352', 'u_wyl', 'Student ID card replacement', 1, desk, '100 THB, paid', 'Student portal',
             [('submitted', 36, 13, 45), ('under_review', 35, 9, 10), ('ready', 33, 14, 0), ('collected', 32, 11, 25)]),
            ('REQ-2026-0480', 'u_kan', 'Enrollment certificate', 1, desk, 'No fee', 'Student portal', [('submitted', 1, 11, 20)]),
            ('REQ-2026-0478', 'u_min', 'Official transcript, 3 copies', 3, desk, '300 THB, payable on collection', 'Web assistant',
             [('submitted', 4, 15, 5), ('under_review', 1, 9, 30)]),
            ('REQ-2026-0471', 'u_li', 'Student ID card replacement', 1, desk, '100 THB, payable on collection', 'Student portal',
             [('submitted', 5, 10, 40), ('under_review', 4, 9, 15), ('ready', 1, 16, 0)]),
            ('REQ-2026-0466', 'u_rah', 'Tuition payment letter', 1, desk, 'No fee', 'Web assistant', [('submitted', 7, 13, 10), ('under_review', 6, 10, 0)]),
            ('REQ-2026-0440', 'u_sof', 'Enrollment certificate', 1, desk, 'No fee', 'Student portal',
             [('submitted', 14, 9, 50), ('under_review', 13, 9, 0), ('ready', 11, 11, 30), ('collected', 8, 14, 20)]),
            # The team members have finished requests only, so the queue of the staff stays as it is.
            ('REQ-2026-0412', 'u_pyae', 'Official transcript, 1 copy', 1, desk, '100 THB, paid', 'Web assistant',
             [('submitted', 25, 10, 5), ('under_review', 24, 9, 30), ('ready', 22, 14, 10), ('collected', 21, 11, 0)]),
            ('REQ-2026-0419', 'u_nang', 'Enrollment certificate', 1, desk, 'No fee', 'Student portal',
             [('submitted', 18, 11, 40), ('under_review', 17, 9, 10), ('ready', 15, 15, 20), ('collected', 14, 10, 30)]),
            ('REQ-2026-0425', 'u_myat', 'Student ID card replacement', 1, desk, '100 THB, paid', 'Student portal',
             [('submitted', 28, 13, 0), ('under_review', 27, 9, 20), ('ready', 24, 14, 40), ('collected', 23, 10, 15)])]
    for rid, uid, kind, copies, delivery, fee, channel, events in reqs:
        times = [(state, iso(day0 - timedelta(days=d) + timedelta(hours=h, minutes=m))) for state, d, h, m in events]
        con.execute('INSERT INTO requests VALUES (?,?,?,?,?,?,?,?,?)', (rid, uid, kind, times[0][1], times[-1][0], copies, delivery, fee, channel))
        con.executemany('INSERT INTO request_events (request_id, status, at) VALUES (?,?,?)', [(rid, state, at) for state, at in times])
    from . import teaching  # imported here, because teaching imports this module
    teaching.seed(con, day0)


SCHEMA_VERSION = 10  # Raise it when SCHEMA changes. The prototype holds only sample data, so a new version rebuilds the database.


# A change that only adds a column keeps the data. Every other change rebuilds the database from the sample data.
MIGRATIONS = {9: ["ALTER TABLE notifications ADD COLUMN link TEXT NOT NULL DEFAULT ''"]}


def init(reset: bool = False) -> None:
    with db() as con:
        version = con.execute('PRAGMA user_version').fetchone()[0]
        if version in MIGRATIONS and version + 1 == SCHEMA_VERSION and con.execute("SELECT 1 FROM sqlite_master WHERE name = 'notifications'").fetchone():
            for sql in MIGRATIONS[version]:
                con.execute(sql)
            con.execute(f'PRAGMA user_version = {SCHEMA_VERSION}')
            version = SCHEMA_VERSION
        if version != SCHEMA_VERSION:
            con.execute('PRAGMA foreign_keys = OFF')
            for (name,) in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'").fetchall():
                con.execute(f'DROP TABLE IF EXISTS {name}')
            con.execute('PRAGMA foreign_keys = ON')
            con.execute(f'PRAGMA user_version = {SCHEMA_VERSION}')
            reset = True
        con.executescript(SCHEMA)
        empty = con.execute('SELECT COUNT(*) AS n FROM users').fetchone()['n'] == 0
        if reset or empty:
            with tx(con):
                seed(con)
