"""Timetable and grades of the sample students. The averages and the next class are computed in code, never by the model."""
from datetime import timedelta

from .config import now

SEMESTER = 'Semester 1/2026'
CREDITS_REQUIRED = 132
POINTS = {'A': 4.0, 'B+': 3.5, 'B': 3.0, 'C+': 2.5, 'C': 2.0, 'D+': 1.5, 'D': 1.0, 'F': 0.0}
DAYS = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday')

# (weekday, start, end, code, title, room, teacher)
_ICT_YEAR_3 = [
    (0, '13:00', '16:00', 'ICT402', 'Artificial Intelligence', 'Room 4-301', 'Dr. Stone'),
    (1, '13:00', '16:00', 'ICT440', 'Project Studio', 'Studio 2', 'Dr. Adams'),
    (2, '13:00', '16:00', 'ICT411', 'Cloud Computing', 'Room 5-102', 'Dr. Kanda'),
    (3, '09:00', '12:00', 'ICT430', 'Mobile Applications', 'Lab 2', 'Dr. Pimchai'),
    (4, '09:00', '12:00', 'ICT450', 'Technical English', 'Room 3-204', 'Ms. Ratana'),
]
TEAM = ('u_pyae', 'u_nang', 'u_myat')  # the team members are students of ICT, year 3, with the timetable of their year
TIMETABLES = {'u_wyl': _ICT_YEAR_3, 'u_john': _ICT_YEAR_3, 'u_nat': _ICT_YEAR_3, **{u: _ICT_YEAR_3 for u in TEAM}}

_COURSES = {
    '1/2024': [('GEN101', 'English Communication I'), ('GEN102', 'Academic Skills'), ('MTH101', 'Calculus I'), ('ICT101', 'Programming Fundamentals'),
               ('ICT102', 'Computer Systems'), ('ICT103', 'Digital Logic')],
    '2/2024': [('GEN111', 'English Communication II'), ('MTH102', 'Discrete Mathematics'), ('STA101', 'Statistics for IT'),
               ('ICT111', 'Object-Oriented Programming'), ('ICT112', 'Data Structures'), ('ICT113', 'Web Fundamentals')],
    '1/2025': [('GEN201', 'Technical Writing'), ('STA101', 'Statistics for IT'), ('ICT201', 'Algorithms'), ('ICT202', 'Operating Systems'),
               ('ICT203', 'Computer Organization'), ('ICT204', 'Systems Analysis')],
    '2/2025': [('ICT301', 'Software Engineering'), ('ICT305', 'Computer Networks'), ('ICT310', 'Database Systems'), ('ICT320', 'Web Technology'),
               ('ICT330', 'Human Computer Interaction')],
}
# One grade for each course above, in the same order.
GRADES = {
    'u_wyl': {'1/2024': 'B+ A B A B+ B', '2/2024': 'B+ B F A B+ B+', '1/2025': 'A B B+ B C+ B+', '2/2025': 'A B+ B B+ B+'},
    'u_john': {'1/2024': 'B B+ C+ B+ B B', '2/2024': 'B C+ C B+ B B', '1/2025': 'B+ B B C+ C B', '2/2025': 'B B+ B A B'},
}
GRADES.update({
    'u_pyae': {'1/2024': 'A B+ A A B+ A', '2/2024': 'A B+ B+ A A B+', '1/2025': 'B+ A B+ A B+ A', '2/2025': 'A B+ A B+ A'},
    'u_nang': {'1/2024': 'B+ B B+ B+ A B', '2/2024': 'B+ B+ B A B B+', '1/2025': 'B+ B+ A B+ B A', '2/2025': 'B+ A B+ B+ A'},
    'u_myat': {'1/2024': 'B B+ B B+ C+ B', '2/2024': 'B B C+ B+ B B', '1/2025': 'B+ B B B C+ B+', '2/2025': 'B B+ B+ B B+'},
})


def timetable(user_id: str) -> list[dict]:
    return [{'weekday': d, 'day': DAYS[d], 'start': s, 'end': e, 'code': c, 'title': t, 'room': r, 'teacher': who}
            for d, s, e, c, t, r, who in TIMETABLES.get(user_id, [])]


def next_class(user_id: str) -> dict | None:
    """The first class that starts after now, in the coming week. 'when' is Today, Tomorrow or the day name."""
    t = now()
    for ahead in range(8):
        day = t + timedelta(days=ahead)
        for c in timetable(user_id):
            if c['weekday'] == day.weekday() and (ahead or c['start'] > t.strftime('%H:%M')):
                return c | {'when': 'Today' if ahead == 0 else 'Tomorrow' if ahead == 1 else c['day']}
    return None


def _average(pairs) -> float | None:
    return round(sum(POINTS[g] for _c, g in pairs) / len(pairs) + 1e-9, 2) if pairs else None


def transcript(user_id: str) -> dict:
    """All grades by semester. A retake replaces the earlier grade in the cumulative average. Every course has 3 credits."""
    latest: dict[str, str] = {}
    semesters = []
    for name, grades in GRADES.get(user_id, {}).items():
        rows = [{'code': code, 'title': title, 'grade': g, 'credits': 3} for (code, title), g in zip(_COURSES[name], grades.split(), strict=True)]
        for r in rows:
            latest[r['code']] = r['grade']
        semesters.append({'name': f'Semester {name}', 'gpa': _average([(r['code'], r['grade']) for r in rows]), 'courses': rows})
    return {'gpa': _average(list(latest.items())), 'credits': 3 * sum(1 for g in latest.values() if g != 'F'), 'required': CREDITS_REQUIRED,
            'semesters': semesters[::-1]}
