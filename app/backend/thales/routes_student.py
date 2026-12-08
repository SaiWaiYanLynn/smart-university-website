"""Pages of the student portal: dashboard, bookings, fees, notifications and requests."""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException

from . import auth
from .common import audit, day_label, parse, time_range, when_label
from .config import now
from .db import db, iso, tx

router = APIRouter(prefix='/api', tags=['student'])
student = auth.require_role('student')

STATUS_LABEL = {'under_review': 'Under review', 'ready': 'Ready', 'collected': 'Collected', 'submitted': 'Submitted'}


def booking_json(r) -> dict:
    s, e = parse(r['start_at']), parse(r['end_at'])
    return {'id': r['id'], 'room': r['room_name'], 'place': r['place'], 'date': day_label(s), 'weekday': s.strftime('%A'),
            'start': s.strftime('%H:%M'), 'end': e.strftime('%H:%M'), 'time': time_range(s, e), 'people': r['people'],
            'status': r['status'], 'start_at': r['start_at'], 'when': when_label(s),
            'reference': f"BK-2026-{r['id']:04d}", 'access_code': f"{r['room_id']}-{4000 + (r['id'] * 37) % 900}", 'booked_at': r['created_at']}


BOOKING_SQL = """SELECT b.id, b.status, b.people, b.created_at, s.start_at, s.end_at, r.id AS room_id, r.name AS room_name, r.place
                 FROM bookings b JOIN slots s ON s.id = b.slot_id JOIN rooms r ON r.id = s.room_id
                 WHERE b.user_id = ? ORDER BY s.start_at"""


def bookings_of(con, uid: str) -> list[dict]:
    return [booking_json(r) for r in con.execute(BOOKING_SQL, (uid,)).fetchall()]


def requests_of(con, uid: str) -> list[dict]:
    rows = con.execute('SELECT * FROM requests WHERE user_id = ? ORDER BY submitted_at DESC', (uid,)).fetchall()
    return [{'id': r['id'], 'type': r['type'], 'submitted': day_label(parse(r['submitted_at'])) + ' ' + str(parse(r['submitted_at']).year),
             'status': r['status'], 'status_label': STATUS_LABEL[r['status']]} for r in rows]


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
    upcoming = [b for b in bookings if b['status'] == 'confirmed' and parse(b['start_at']) >= t]
    nxt = upcoming[0] if upcoming else None
    return {
        'name': user['name'], 'today': f'{t.strftime("%A")} {t.day} {t.strftime("%B %Y")}', 'greeting': 'Good morning' if t.hour < 12 else 'Good afternoon',
        'balance': {'amount': balance, 'note': note},
        'open_requests': {'count': len(open_reqs), 'note': (open_reqs[0]['id'] + ' is ' + open_reqs[0]['status_label'].lower()) if open_reqs else 'No open request'},
        'next_booking': {'title': nxt['when'], 'note': f"{nxt['room']}, {nxt['date']}"} if nxt else {'title': 'None', 'note': 'No upcoming booking'},
        'next_class': {'title': 'Thu 09:00', 'note': 'ICT430 Mobile Applications, Lab 2'},
        'gpa': {'title': '3.43', 'note': '66 of 132 credits earned'},
        'loans': {'title': '2 books', 'note': 'Next due on 22 October'},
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
                       'read': bool(r['read'])} for r in rows], 'unread': sum(1 for r in rows if not r['read'])}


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
        events = con.execute('SELECT status, at FROM request_events WHERE request_id = ? ORDER BY at', (request_id,)).fetchall()
    reached = {e['status']: e['at'] for e in events}
    return {'id': r['id'], 'type': r['type'], 'status': r['status'], 'status_label': STATUS_LABEL[r['status']], 'copies': r['copies'],
            'delivery': r['delivery'], 'fee': r['fee'], 'channel': r['channel'], 'submitted_at': r['submitted_at'],
            'steps': [{'status': k, 'label': STATUS_LABEL[k], 'at': reached.get(k)} for k in ('submitted', 'under_review', 'ready', 'collected')]}
