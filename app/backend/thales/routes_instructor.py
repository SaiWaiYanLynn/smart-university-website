"""The instructor console: my classes, the attendance of each class, my advisees."""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException

from . import auth, teaching
from .common import audit, day_label
from .config import now
from .db import db, tx

router = APIRouter(prefix='/api/instructor', tags=['instructor'])
instructor = auth.require_role('instructor')


def own_course(user, code: str) -> dict:
    """The course, if this instructor teaches it. Another instructor gets 404, so the code of a course says nothing."""
    c = teaching.course(code.upper())
    if c is None or c['instructor_id'] != user['id']:
        raise HTTPException(404, 'You do not teach this course.')
    return c


def class_json(c: dict, roster: list[dict]) -> dict:
    total = sum(r['present'] for r in roster)
    held = sum(r['held'] for r in roster)
    return {'code': c['code'], 'title': c['title'], 'day': c['day'], 'weekday': c['weekday'], 'start': c['start'], 'end': c['end'], 'room': c['room'], 'students': len(roster),
            'held': teaching.HELD, 'average': round(100 * total / held) if held else None, 'below': sum(1 for r in roster if r['status'] == 'below'), 'limit': sum(1 for r in roster if r['status'] == 'limit')}


@router.get('/overview')
def overview(user=Depends(instructor)):
    with db() as con:
        classes = [class_json(c, teaching.roster(con, c['code'])) for c in teaching.courses_of(user['id'])]
        advisees = teaching.advisee_rows(con, user['id'])
    t = now()
    nxt = None
    for ahead in range(8):
        day = t + timedelta(days=ahead)
        for c in sorted(classes, key=lambda x: x['start']):
            if c['weekday'] == day.weekday() and (ahead or c['start'] > t.strftime('%H:%M')):
                nxt = c | {'when': 'Today' if ahead == 0 else 'Tomorrow' if ahead == 1 else c['day']}
                break
        if nxt:
            break
    return {'today': f"{t.strftime('%A')} {day_label(t)} {t.year}", 'classes': classes, 'next_class': nxt, 'advisees': len(advisees),
            'below': sum(c['below'] for c in classes), 'limit': sum(c['limit'] for c in classes), 'advisee_flags': sum(1 for a in advisees if a['flags'])}


@router.get('/classes/{code}')
def class_detail(code: str, user=Depends(instructor)):
    c = own_course(user, code)
    with db() as con:
        roster = teaching.roster(con, c['code'])
        audit(con, user, 'read.attendance', c['code'], f'{len(roster)} students')
    return class_json(c, roster) | {'roster': roster, 'rule': 'A student must attend at least 80 percent of the classes, or cannot take the final exam (Student Handbook 2.1).',
                                    'sessions': teaching.session_dates(c['code'], now().date())}


@router.post('/classes/{code}/warn')
def warn(code: str, user=Depends(instructor)):
    """Sends the absence warning to every student at the limit or below it. The page asks the instructor to confirm first."""
    c = own_course(user, code)
    with db() as con:
        with tx(con):
            result = teaching.send_warnings(con, user, c['code'])
    return result


@router.get('/advisees')
def advisees(user=Depends(instructor)):
    with db() as con:
        rows = teaching.advisee_rows(con, user['id'])
        audit(con, user, 'read.advisees', 'own advisees', f'{len(rows)} students')
    return {'items': rows}
