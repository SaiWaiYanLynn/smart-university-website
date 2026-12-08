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
  status TEXT NOT NULL DEFAULT 'confirmed', created_at TEXT NOT NULL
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
CREATE TABLE IF NOT EXISTS notifications (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL REFERENCES users(id),
  title TEXT NOT NULL, body TEXT NOT NULL, created_at TEXT NOT NULL, read INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS conversations (
  id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, user_id TEXT NOT NULL REFERENCES users(id),
  owner TEXT NOT NULL DEFAULT 'assistant', staff_id TEXT, reason TEXT, handed_at TEXT, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER NOT NULL REFERENCES conversations(id),
  sender TEXT NOT NULL, sender_name TEXT, body TEXT NOT NULL, file_id INTEGER, trace TEXT, mode TEXT, data TEXT, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS files (
  id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id TEXT NOT NULL REFERENCES users(id), name TEXT NOT NULL,
  path TEXT NOT NULL, mime TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pending_actions (
  id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER NOT NULL REFERENCES conversations(id),
  tool TEXT NOT NULL, args TEXT NOT NULL, summary TEXT NOT NULL, created_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'waiting'
);
CREATE TABLE IF NOT EXISTS audit (
  id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, actor_id TEXT NOT NULL, actor_name TEXT NOT NULL,
  action TEXT NOT NULL, target TEXT NOT NULL, detail TEXT NOT NULL
);
"""

USERS = [
    ('u_wyl', 'Wai Yan Lynn', 'student', 'wai.yan.lynn@thales.example', 'thales', '67111411', '67111411', 'ICT', 3, None, 'WL'),
    ('u_john', 'John', 'student', 'john@thales.example', 'thales', '67111422', '67111422', 'ICT', 3, None, 'JO'),
    ('u_sk', 'Siriporn K.', 'staff', 'siriporn.k@thales.example', 'thales', 'siriporn.k', None, None, None, 'Student Services', 'SK'),
]
ROOMS = [
    ('B2', 'Library Room B2', 6, 'Library, floor 2'),
    ('B4', 'Library Room B4', 8, 'Library, floor 4'),
    ('C1', 'Learning Commons C1', 8, 'Learning Commons'),
    ('C2', 'Learning Commons C2', 4, 'Learning Commons'),
]
# Start hours of the two-hour slots of each room.
SLOT_HOURS = {'B2': (9, 11, 13, 15), 'B4': (10, 12, 14, 16), 'C1': (9, 11, 13, 15), 'C2': (10, 12, 14, 16)}
# Days with free slots, counted from the demo date (Thursday 15 October 2026). Weekends are left out.
SLOT_DAYS = (0, 1, 4, 5, 6, 7, 8, 11, 12, 13)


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
    for t in ('pending_actions', 'messages', 'files', 'conversations', 'notifications', 'request_events', 'requests', 'payments', 'charges',
              'bookings', 'slots', 'rooms', 'users', 'audit'):
        con.execute(f'DELETE FROM {t}')
    con.execute("DELETE FROM sqlite_sequence")
    con.executemany('INSERT INTO users VALUES (?,?,?,?,?,?,?,?,?,?,?)', USERS)
    con.executemany('INSERT INTO rooms VALUES (?,?,?,?)', ROOMS)
    for room_id, _n, _c, _p in ROOMS:
        for d in SLOT_DAYS:
            for h in SLOT_HOURS[room_id]:
                s = day0 + timedelta(days=d, hours=h)
                con.execute('INSERT INTO slots (room_id, start_at, end_at) VALUES (?,?,?)', (room_id, iso(s), iso(s + timedelta(hours=2))))
    # An existing booking so that the dashboard has a next booking: Learning Commons C2 on Tuesday 20 October, 10:00.
    row = con.execute("SELECT id FROM slots WHERE room_id='C2' AND start_at=?", (iso(day0 + timedelta(days=5, hours=10)),)).fetchone()
    con.execute("UPDATE slots SET status='booked' WHERE id=?", (row['id'],))
    con.execute("INSERT INTO bookings (slot_id, user_id, people, created_at) VALUES (?,?,?,?)", (row['id'], 'u_wyl', 3, iso(start - timedelta(days=2))))
    for uid in ('u_wyl', 'u_john'):
        con.execute("INSERT INTO charges (user_id, description, amount, due_date) VALUES (?,?,?,?)",
                    (uid, 'Tuition, Semester 1/2026', 12500, '2026-11-27'))
    for desc, due, paid_at in (('Tuition, Semester 1/2025', '2025-06-27', '2025-06-20T10:15:00'), ('Tuition, Semester 2/2025', '2025-11-27', '2025-11-18T09:40:00')):
        cur = con.execute("INSERT INTO charges (user_id, description, amount, due_date, status) VALUES (?,?,?,?, 'paid')", ('u_wyl', desc, 12500, due))
        con.execute('INSERT INTO payments (charge_id, amount, recorded_by, recorded_at) VALUES (?,?,?,?)', (cur.lastrowid, 12500, 'u_sk', paid_at))
    notes = [('Your request is under review', 'REQ-2026-0481 is under review at the Registrar.', start, 0),
             ('Request submitted', 'REQ-2026-0481, official transcript, 2 copies.', day0 - timedelta(days=1) + timedelta(hours=14, minutes=31), 1)]
    for title, body, at, read in notes:
        con.execute('INSERT INTO notifications (user_id, title, body, created_at, read) VALUES (?,?,?,?,?)', ('u_wyl', title, body, iso(at), read))
    # Each request: id, type, copies, delivery, fee, channel, and the states it reached as (state, days before today, hour, minute).
    desk = 'Collect at the Registrar'
    reqs = [('REQ-2026-0481', 'Official transcript, 2 copies', 2, desk, '200 THB, payable on collection', 'Web assistant',
             [('submitted', 1, 14, 31), ('under_review', 0, 8, 45)]),
            ('REQ-2026-0455', 'Enrollment certificate', 1, desk, 'No fee', 'Student portal',
             [('submitted', 10, 10, 5), ('under_review', 9, 9, 20), ('ready', 6, 15, 40)]),
            ('REQ-2026-0398', 'Tuition payment letter', 1, desk, 'No fee', 'Student portal',
             [('submitted', 22, 11, 12), ('under_review', 21, 9, 0), ('ready', 20, 13, 30), ('collected', 19, 10, 15)]),
            ('REQ-2026-0352', 'Student ID card replacement', 1, desk, '100 THB, paid', 'Student portal',
             [('submitted', 36, 13, 45), ('under_review', 35, 9, 10), ('ready', 33, 14, 0), ('collected', 32, 11, 25)])]
    for rid, kind, copies, delivery, fee, channel, events in reqs:
        times = [(state, iso(day0 - timedelta(days=d) + timedelta(hours=h, minutes=m))) for state, d, h, m in events]
        con.execute('INSERT INTO requests VALUES (?,?,?,?,?,?,?,?,?)', (rid, 'u_wyl', kind, times[0][1], times[-1][0], copies, delivery, fee, channel))
        con.executemany('INSERT INTO request_events (request_id, status, at) VALUES (?,?,?)', [(rid, state, at) for state, at in times])


SCHEMA_VERSION = 3  # Raise it when SCHEMA changes. The prototype holds only sample data, so a new version rebuilds the database.


def init(reset: bool = False) -> None:
    with db() as con:
        if con.execute('PRAGMA user_version').fetchone()[0] != SCHEMA_VERSION:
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
