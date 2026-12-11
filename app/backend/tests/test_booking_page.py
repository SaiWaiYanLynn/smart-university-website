"""The booking page: the day view of the rooms, and a booking without the chat."""
from thales.config import settings

from .conftest import sign_in


def day(client, h, date='2026-12-17'):
    return client.get(f'/api/rooms?date={date}', headers=h).json()


def slot(view, room, start):
    return next(s for r in view['rooms'] if r['id'] == room for s in r['slots'] if s['start'] == start)


def test_the_days_are_the_next_eight_weekdays(client):
    v = day(client, sign_in(client), date='')
    assert v['date'] == '2026-12-15' and len(v['days']) == 8
    assert [d['label'] for d in v['days'][3:5]] == ['Fri 18 Dec', 'Mon 21 Dec']


def test_book_from_the_page_and_see_it_as_mine(client):
    wyl, john = sign_in(client), sign_in(client, '67111422')
    s = slot(day(client, wyl), 'B2', '13:00')
    assert s['state'] == 'free'
    r = client.post('/api/bookings', headers=wyl, json={'slot_id': s['slot_id'], 'people': 4})
    assert r.status_code == 200 and r.json()['channel'] == 'on the booking page' and r.json()['room'] == 'Library Room B2'
    after = day(client, wyl)
    assert slot(after, 'B2', '13:00')['state'] == 'mine' and slot(after, 'C1', '13:00')['state'] == 'clash'
    assert slot(day(client, john), 'B2', '13:00')['state'] == 'booked'
    r = client.post('/api/bookings', headers=john, json={'slot_id': s['slot_id'], 'people': 2})
    assert r.status_code == 409 and 'a moment ago' in r.json()['detail']
    r = client.post('/api/bookings', headers=wyl, json={'slot_id': slot(after, 'C1', '13:00')['slot_id'], 'people': 2})
    assert r.status_code == 409 and 'already have a booking' in r.json()['detail']


def test_a_room_that_is_too_small_or_a_wrong_slot_is_refused(client):
    h = sign_in(client)
    s = slot(day(client, h), 'C2', '14:00')
    assert client.post('/api/bookings', headers=h, json={'slot_id': s['slot_id'], 'people': 6}).status_code == 409
    assert client.post('/api/bookings', headers=h, json={'slot_id': 99999, 'people': 2}).status_code == 404
    assert client.post('/api/bookings', headers=h, json={'slot_id': s['slot_id'], 'people': 0}).status_code == 422
    assert client.post('/api/bookings', headers=sign_in(client, 'siriporn.k'), json={'slot_id': s['slot_id'], 'people': 2}).status_code == 403


def test_a_started_time_is_past_and_cannot_be_booked(client):
    h = sign_in(client)
    s = slot(day(client, h, '2026-12-15'), 'B2', '09:00')
    old = settings.demo_start
    settings.demo_start = '2026-12-15T10:00:00'
    try:
        assert slot(day(client, h, '2026-12-15'), 'B2', '09:00')['state'] == 'past'
        r = client.post('/api/bookings', headers=h, json={'slot_id': s['slot_id'], 'people': 2})
    finally:
        settings.demo_start = old
    assert r.status_code == 409 and 'already started' in r.json()['detail']
