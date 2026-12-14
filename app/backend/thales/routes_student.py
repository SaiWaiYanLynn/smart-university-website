"""Pages of the student portal: dashboard, studies, library, bookings, fees, notifications and requests."""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from . import academics, auth, documents, handbook, library, teaching, tools
from .common import audit, day_label, parse, time_range, when_label
from .config import now
from .db import db, iso, tx

router = APIRouter(prefix='/api', tags=['student'])
student = auth.require_role('student')


def booking_json(r) -> dict:
    s, e = parse(r['start_at']), parse(r['end_at'])
    return {'id': r['id'], 'room': r['room_name'], 'place': r['place'], 'date': day_label(s), 'weekday': s.strftime('%A'), 'year': s.year, 'channel': r['channel'],
            'start': s.strftime('%H:%M'), 'end': e.strftime('%H:%M'), 'time': time_range(s, e), 'people': r['people'],
            'status': r['status'], 'start_at': r['start_at'], 'when': when_label(s),
            'reference': f"BK-2026-{r['id']:04d}", 'access_code': f"{r['room_id']}-{4000 + (r['id'] * 37) % 900}", 'booked_at': r['created_at']}


BOOKING_SQL = """SELECT b.id, b.status, b.people, b.created_at, b.channel, s.start_at, s.end_at, r.id AS room_id, r.name AS room_name, r.place
                 FROM bookings b JOIN slots s ON s.id = b.slot_id JOIN rooms r ON r.id = s.room_id
                 WHERE b.user_id = ? ORDER BY s.start_at"""


def bookings_of(con, uid: str) -> list[dict]:
    return [booking_json(r) for r in con.execute(BOOKING_SQL, (uid,)).fetchall()]


def requests_of(con, uid: str) -> list[dict]:
    rows = con.execute('SELECT * FROM requests WHERE user_id = ? ORDER BY submitted_at DESC, id DESC', (uid,)).fetchall()
    return [{'id': r['id'], 'type': r['type'], 'submitted': day_label(parse(r['submitted_at'])) + ' ' + str(parse(r['submitted_at']).year),
             'status': r['status'], 'status_label': documents.STATUS_LABEL[r['status']]} for r in rows]


@router.get('/dashboard')
def dashboard(user=Depends(student)):
    t = now()
    with db() as con:
        open_charges = con.execute("SELECT * FROM charges WHERE user_id = ? AND status = 'open' ORDER BY due_date", (user['id'],)).fetchall()
        balance = sum(c['amount'] for c in open_charges)
        slip = con.execute("SELECT handed_at FROM conversations WHERE user_id = ? AND kind = 'student_chat' AND reason = 'payment_slip' ORDER BY id DESC LIMIT 1",
                           (user['id'],)).fetchone()
        if not open_charges:
            note = 'Paid. No open charge'
        elif slip and slip['handed_at']:
            note = 'Slip under review since ' + parse(slip['handed_at']).strftime('%-d %b')
        else:
            note = 'Due ' + parse(open_charges[0]['due_date']).strftime('%-d %b')
        reqs = requests_of(con, user['id'])
        open_reqs = [r for r in reqs if r['status'] in ('submitted', 'under_review')]
        bookings = bookings_of(con, user['id'])
        loans = library.loans_of(con, user['id'])
    cls, record = academics.next_class(user['id']), academics.transcript(user['id'])
    upcoming = [b for b in bookings if b['status'] == 'confirmed' and parse(b['start_at']) >= t]
    nxt = upcoming[0] if upcoming else None
    return {
        'name': user['name'], 'today': f'{t.strftime("%A")} {t.day} {t.strftime("%B %Y")}', 'greeting': 'Good morning' if t.hour < 12 else 'Good afternoon',
        'balance': {'amount': balance, 'note': note},
        'open_requests': {'count': len(open_reqs), 'note': (open_reqs[0]['id'] + ' is ' + open_reqs[0]['status_label'].lower()) if open_reqs else 'No open request'},
        'next_booking': {'title': nxt['when'], 'note': f"{nxt['room']}, {nxt['date']}"} if nxt else {'title': 'None', 'note': 'No upcoming booking'},
        'next_class': {'title': f"{cls['when']} {cls['start']}", 'note': f"{cls['code']} {cls['title']}, {cls['room']}"} if cls else {'title': 'None', 'note': 'No class in your timetable'},
        'gpa': {'title': f"{record['gpa']:.2f}", 'note': f"{record['credits']} of {record['required']} credits earned"} if record['gpa'] is not None else {'title': 'None', 'note': 'No grade yet'},
        'loans': {'title': f"{len(loans)} book{'s' if len(loans) != 1 else ''}", 'note': f"Next due on {loans[0]['due_short']}" if loans else 'No book on loan'},
        'requests': reqs[:3], 'bookings': upcoming[:3],
    }


@router.get('/bookings')
def bookings(tab: str = 'upcoming', user=Depends(student)):
    t = now()
    with db() as con:
        rows = bookings_of(con, user['id'])
    if tab == 'all':
        out = rows
    elif tab == 'upcoming':
        out = [b for b in rows if b['status'] == 'confirmed' and parse(b['start_at']) >= t]
    elif tab == 'past':
        out = [b for b in rows if b['status'] == 'confirmed' and parse(b['start_at']) < t]
    elif tab == 'cancelled':
        out = [b for b in rows if b['status'] == 'cancelled']
    else:
        raise HTTPException(400, 'The tab must be all, upcoming, past or cancelled.')
    counts = {'all': len(rows), 'upcoming': sum(1 for b in rows if b['status'] == 'confirmed' and parse(b['start_at']) >= t),
              'past': sum(1 for b in rows if b['status'] == 'confirmed' and parse(b['start_at']) < t),
              'cancelled': sum(1 for b in rows if b['status'] == 'cancelled')}
    return {'tab': tab, 'items': out, 'counts': counts}


def own_booking(con, booking_id: int, user):
    r = con.execute(BOOKING_SQL.replace('WHERE b.user_id = ?', 'WHERE b.user_id = ? AND b.id = ?'), (user['id'], booking_id)).fetchone()
    if r is None:
        raise HTTPException(404, 'This booking does not exist, or it is not yours.')
    return r


@router.get('/rooms')
def rooms(date: str = '', user=Depends(student)):
    """The rooms of one day with the state of every time, for the booking page."""
    t = now()
    with db() as con:
        days = [r[0] for r in con.execute('SELECT DISTINCT substr(start_at, 1, 10) FROM slots WHERE start_at > ? ORDER BY 1 LIMIT 8', (iso(t),))]
        day = date if date in days else (days[0] if days else '')
        own = con.execute("""SELECT s.id, s.start_at, s.end_at FROM bookings b JOIN slots s ON s.id = b.slot_id
                             WHERE b.user_id = ? AND b.status = 'confirmed'""", (user['id'],)).fetchall()
        out = []
        for room in con.execute('SELECT * FROM rooms ORDER BY name').fetchall():
            slots = []
            for s in con.execute('SELECT * FROM slots WHERE room_id = ? AND substr(start_at, 1, 10) = ? ORDER BY start_at', (room['id'], day)).fetchall():
                state = ('mine' if any(o['id'] == s['id'] for o in own)
                         else 'past' if s['start_at'] <= iso(t)
                         else 'booked' if s['status'] != 'open'
                         else 'clash' if any(o['start_at'] < s['end_at'] and o['end_at'] > s['start_at'] for o in own)
                         else 'free')
                slots.append({'slot_id': s['id'], 'start': s['start_at'][11:16], 'end': s['end_at'][11:16], 'state': state})
            out.append({'id': room['id'], 'name': room['name'], 'place': room['place'], 'capacity': room['capacity'], 'slots': slots})
    return {'days': [{'date': d, 'label': f"{parse(d).strftime('%a')} {parse(d).day} {parse(d).strftime('%b')}"} for d in days], 'date': day, 'rooms': out}


class BookIn(BaseModel):
    slot_id: int
    people: int = Field(ge=1, le=12)


REFUSALS = {'past': 'That time has already started. Choose a later time.',
            'clash': 'You already have a booking at that time. You can hold one room at a time slot.',
            'taken': 'Someone took that time a moment ago. Choose another one.'}


@router.post('/bookings')
def create_booking(body: BookIn, user=Depends(student)):
    """Booking from the page. It runs the same rules as a yes in the chat."""
    with db() as con:
        room = con.execute('SELECT r.* FROM slots s JOIN rooms r ON r.id = s.room_id WHERE s.id = ?', (body.slot_id,)).fetchone()
        if room is None:
            raise HTTPException(404, 'That time does not exist.')
        if body.people > room['capacity']:
            raise HTTPException(409, f"{room['name']} holds up to {room['capacity']} people. Choose a bigger room.")
        outcome = tools.apply_booking(con, user, {'slot_id': body.slot_id, 'people': body.people, 'channel': 'on the booking page'})
        data = outcome.data or {}
        if 'booking_id' not in data:
            raise HTTPException(409, REFUSALS[data['refused']])
        return booking_json(own_booking(con, data['booking_id'], user))


@router.get('/bookings/{booking_id}')
def booking_detail(booking_id: int, user=Depends(student)):
    with db() as con:
        return booking_json(own_booking(con, booking_id, user))


@router.post('/bookings/{booking_id}/cancel')
def cancel_booking(booking_id: int, user=Depends(student)):
    with db() as con:
        with tx(con):
            r = own_booking(con, booking_id, user)
            if r['status'] != 'confirmed':
                raise HTTPException(409, 'This booking is already cancelled.')
            if parse(r['start_at']) - now() < timedelta(hours=2):
                raise HTTPException(409, 'You can cancel up to 2 hours before the start time. After that the booking stays and the room is held for your group.')
            con.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
            con.execute("UPDATE slots SET status = 'open' WHERE id = (SELECT slot_id FROM bookings WHERE id = ?)", (booking_id,))
            audit(con, user, 'booking.cancel', f'booking {booking_id}', f"{r['room_name']} {r['start_at']}")
        return booking_json(own_booking(con, booking_id, user))


@router.get('/studies')
def studies(user=Depends(student)):
    with db() as con:
        audit(con, user, 'read.grades', f"student {user['student_no']}", 'Own timetable and grades')
        attendance = teaching.student_attendance(con, user['id'])
    return {'semester': academics.SEMESTER, 'today': now().weekday(), 'timetable': academics.timetable(user['id']), 'attendance': attendance,
            'next': academics.next_class(user['id'])} | academics.transcript(user['id'])


@router.get('/library')
def library_page(q: str = '', user=Depends(student)):
    with db() as con:
        return {'loans': library.loans_of(con, user['id']), 'books': library.search(con, q[:80])}


@router.post('/library/loans/{loan_id}/renew')
def renew_loan(loan_id: int, user=Depends(student)):
    with db() as con:
        if not any(x['id'] == loan_id for x in library.loans_of(con, user['id'])):
            raise HTTPException(404, 'This loan does not exist, or it is not yours.')
        with tx(con):
            done, message = library.renew(con, user, loan_id)
    if not done:
        raise HTTPException(409, message)
    return {'message': message}


@router.get('/fees')
def fees(user=Depends(student)):
    with db() as con:
        rows = con.execute('SELECT c.*, p.recorded_at FROM charges c LEFT JOIN payments p ON p.charge_id = c.id WHERE c.user_id = ? ORDER BY c.due_date', (user['id'],)).fetchall()
        slip = con.execute("SELECT handed_at FROM conversations WHERE user_id = ? AND kind = 'student_chat' AND reason = 'payment_slip' ORDER BY id DESC LIMIT 1",
                           (user['id'],)).fetchone()
    items = [{'id': r['id'], 'description': r['description'], 'amount': r['amount'], 'due': day_label(parse(r['due_date'] + 'T00:00:00')) + ' ' + r['due_date'][:4],
              'status': r['status'], 'paid_on': day_label(parse(r['recorded_at'])) if r['recorded_at'] else None} for r in rows]
    return {'balance': sum(i['amount'] for i in items if i['status'] == 'open'), 'items': items,
            'slip_under_review': bool(slip and slip['handed_at']) and any(i['status'] == 'open' for i in items)}


@router.get('/notifications')
def notifications(user=Depends(student)):
    with db() as con:
        rows = con.execute('SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC, id DESC', (user['id'],)).fetchall()
    return {'items': [{'id': r['id'], 'title': r['title'], 'body': r['body'], 'at': iso(parse(r['created_at'])), 'when': day_label(parse(r['created_at'])) + ', ' + parse(r['created_at']).strftime('%H:%M'),
                       'read': bool(r['read']), 'link': r['link']} for r in rows], 'unread': sum(1 for r in rows if not r['read'])}


@router.post('/notifications/{notification_id}/read')
def read_one(notification_id: int, user=Depends(student)):
    with db() as con:
        done = con.execute('UPDATE notifications SET read = 1 WHERE id = ? AND user_id = ?', (notification_id, user['id'])).rowcount
    if not done:
        raise HTTPException(404, 'This notification does not exist, or it is not yours.')
    return {'ok': True}


@router.post('/notifications/read-all')
def read_all(user=Depends(student)):
    with db() as con:
        con.execute('UPDATE notifications SET read = 1 WHERE user_id = ?', (user['id'],))
    return {'ok': True}


@router.get('/requests')
def requests(user=Depends(student)):
    with db() as con:
        return {'items': requests_of(con, user['id'])}


@router.get('/requests/{request_id}')
def request_detail(request_id: str, user=Depends(student)):
    with db() as con:
        r = con.execute('SELECT * FROM requests WHERE id = ? AND user_id = ?', (request_id, user['id'])).fetchone()
        if r is None:
            raise HTTPException(404, 'This request does not exist, or it is not yours.')
        return documents.detail_json(con, r)


@router.get('/handbook')
def read_handbook():
    """Public: a guest can read the rules."""
    return {'title': handbook.TITLE, 'sections': [{k: s[k] for k in ('number', 'chapter', 'title', 'text')} for s in handbook.SECTIONS]}
