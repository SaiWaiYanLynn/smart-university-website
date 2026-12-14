"""Classes, attendance and advisees of the instructors.

Two instructors have an account: Dr. Adams teaches ICT440 on Tuesday and Dr. Stone teaches ICT402 on Monday. Both courses are in the timetable of the ICT students.
The rule is Student Handbook section 2.1: a student must attend at least 80 percent of the classes of a course, or cannot take the final exam.
"""
from datetime import date, timedelta
import math

from . import academics
from .common import audit, notify, parse
from .config import now
from .db import iso

HELD = 12            # classes held so far in each course
MIN_SHARE = 0.8      # Student Handbook 2.1
ALLOWED = math.floor(HELD * (1 - MIN_SHARE) + 1e-9)  # 2 absences are the most that keeps 80 percent

# instructor id -> (name as the timetable writes it, the courses of that instructor)
INSTRUCTORS = {'u_anan': ('Dr. Adams', ['ICT440']), 'u_suda': ('Dr. Stone', ['ICT402'])}
ADVISEES = {'u_anan': ['u_wyl', 'u_john', 'u_nat'], 'u_suda': ['u_min', 'u_aye']}
TESTER_ADVISOR = 'u_anan'

# Number of classes that each student missed, by course. The sessions are the same for everybody: the 4th, 8th and 11th class.
MISSED = {'ICT440': {'u_wyl': 1, 'u_john': 3, 'u_nat': 2, 'u_min': 0, 'u_aye': 1}, 'ICT402': {'u_wyl': 0, 'u_john': 2, 'u_nat': 1, 'u_min': 3, 'u_aye': 0}}
MISSED_SESSIONS = (3, 7, 10)


def course(code: str) -> dict | None:
    """The timetable row of a course, with its instructor."""
    for who, (_name, codes) in INSTRUCTORS.items():
        if code in codes:
            for row in academics._ICT_YEAR_3:
                if row[3] == code:
                    return {'code': code, 'title': row[4], 'weekday': row[0], 'day': academics.DAYS[row[0]], 'start': row[1], 'end': row[2], 'room': row[5], 'instructor_id': who}
    return None


def courses_of(user_id: str) -> list[dict]:
    return [course(c) for c in INSTRUCTORS.get(user_id, ('', []))[1]]


def session_dates(code: str, today: date) -> list[str]:
    """The dates of the HELD classes before today, the oldest first."""
    c = course(code)
    d = today - timedelta(days=1)
    out: list[date] = []
    while len(out) < HELD:
        if d.weekday() == c['weekday']:
            out.append(d)
        d -= timedelta(days=1)
    return [x.isoformat() for x in reversed(out)]


def seed(con, day0, testers: bool) -> None:
    """Writes the attendance of every ICT student in the two courses, and the advisees."""
    today = day0.date()
    students = [r['id'] for r in con.execute("SELECT id FROM users WHERE role = 'student' AND program = 'ICT' ORDER BY student_no")]
    for code, missed in MISSED.items():
        dates = session_dates(code, today)
        for uid in students:
            count = missed.get(uid, missed['u_wyl'])  # a tester has the record of Wai Yan Lynn
            absent = {dates[i] for i in MISSED_SESSIONS[:count]}
            con.executemany('INSERT INTO attendance (course, student_id, session, present) VALUES (?,?,?,?)', [(code, uid, d, 0 if d in absent else 1) for d in dates])
    advisees = {k: list(v) for k, v in ADVISEES.items()}
    if testers:
        advisees[TESTER_ADVISOR] += [r['id'] for r in con.execute("SELECT id FROM users WHERE id IN ('u_pyae', 'u_nang', 'u_myat')")]
    for adv, ids in advisees.items():
        con.executemany('INSERT INTO advisees (instructor_id, student_id) VALUES (?,?)', [(adv, i) for i in ids])


def status(present: int, held: int) -> str:
    missed = held - present
    if present / held < MIN_SHARE:
        return 'below'
    return 'limit' if missed == ALLOWED else 'ok'


STATUS_TEXT = {'below': 'Below 80 percent', 'limit': 'At the limit', 'ok': 'On track'}


def roster(con, code: str) -> list[dict]:
    rows = con.execute('SELECT u.id, u.name, u.student_no, u.year, COUNT(a.session) AS held, SUM(a.present) AS present FROM attendance a JOIN users u ON u.id = a.student_id '
                       'WHERE a.course = ? GROUP BY u.id ORDER BY u.name', (code,)).fetchall()
    out = []
    for r in rows:
        missed = [x['session'] for x in con.execute('SELECT session FROM attendance WHERE course = ? AND student_id = ? AND present = 0 ORDER BY session', (code, r['id']))]
        st = status(r['present'], r['held'])
        out.append({'id': r['id'], 'name': r['name'], 'student_no': r['student_no'], 'held': r['held'], 'present': r['present'], 'missed': r['held'] - r['present'],
                    'percent': round(100 * r['present'] / r['held']), 'status': st, 'status_text': STATUS_TEXT[st], 'missed_dates': missed})
    # The students with the most to lose come first.
    order = {'below': 0, 'limit': 1, 'ok': 2}
    return sorted(out, key=lambda x: (order[x['status']], x['name']))


def at_risk(con, code: str) -> list[dict]:
    return [r for r in roster(con, code) if r['status'] != 'ok']


def warning_text(code: str, title: str, row: dict) -> tuple[str, str]:
    head = f'Absence warning, {code}'
    if row['status'] == 'below':
        body = f"You attended {row['present']} of {row['held']} classes of {title} ({row['percent']} percent). The rule is 80 percent. Talk to your instructor about the final exam."
    else:
        body = f"You attended {row['present']} of {row['held']} classes of {title} ({row['percent']} percent). One more absence puts you below the 80 percent rule for the final exam."
    return head, body


def send_warnings(con, instructor, code: str) -> dict:
    """Sends one notification to each student at the limit or below it. A student who got the same warning today is skipped. The caller holds the transaction."""
    c = course(code)
    sent, skipped = [], []
    today = now().strftime('%Y-%m-%d')
    for row in at_risk(con, code):
        head, body = warning_text(code, c['title'], row)
        if con.execute("SELECT 1 FROM notifications WHERE user_id = ? AND title = ? AND substr(created_at, 1, 10) = ?", (row['id'], head, today)).fetchone():
            skipped.append(row['name'])
            audit(con, instructor, 'attendance.skipped', code, f"{row['name']} got this warning today")
            continue
        notify(con, row['id'], head, body, '/studies')
        audit(con, instructor, 'attendance.warn', code, f"{row['name']}, {row['present']} of {row['held']} classes")
        sent.append(row['name'])
    return {'sent': sent, 'skipped': skipped}


def student_attendance(con, user_id: str) -> list[dict]:
    """The attendance of one student in each course that has a record, for the Studies page."""
    out = []
    for r in con.execute('SELECT course, COUNT(*) AS held, SUM(present) AS present FROM attendance WHERE student_id = ? GROUP BY course ORDER BY course', (user_id,)):
        c = course(r['course'])
        st = status(r['present'], r['held'])
        out.append({'code': r['course'], 'title': c['title'], 'present': r['present'], 'held': r['held'], 'percent': round(100 * r['present'] / r['held']), 'status': st, 'status_text': STATUS_TEXT[st]})
    return out


def advisee_rows(con, instructor_id: str) -> list[dict]:
    out = []
    for r in con.execute('SELECT u.* FROM advisees a JOIN users u ON u.id = a.student_id WHERE a.instructor_id = ? ORDER BY u.name', (instructor_id,)):
        t = academics.transcript(r['id'])
        owes = con.execute("SELECT COALESCE(SUM(amount), 0) AS n FROM charges WHERE user_id = ? AND status = 'open'", (r['id'],)).fetchone()['n']
        reqs = con.execute("SELECT COUNT(*) AS n FROM requests WHERE user_id = ? AND status != 'collected'", (r['id'],)).fetchone()['n']
        flags = []
        for code in sum((v[1] for v in INSTRUCTORS.values()), []):
            for x in roster(con, code):
                if x['id'] == r['id'] and x['status'] != 'ok':
                    flags.append(f"{code}: {x['status_text'].lower()} ({x['percent']}%)")
        out.append({'id': r['id'], 'name': r['name'], 'student_no': r['student_no'], 'program': r['program'], 'year': r['year'], 'gpa': t['gpa'], 'credits': t['credits'], 'required': t['required'],
                    'owes': owes, 'open_requests': reqs, 'flags': flags})
    return out
