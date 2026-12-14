from .conftest import sign_in


def test_wrong_password_is_refused(client):
    r = client.post('/api/login', json={'username': '67111411', 'password': 'nope'})
    assert r.status_code == 401


def test_calls_without_token_are_refused(client):
    assert client.get('/api/dashboard').status_code == 401


def test_staff_cannot_use_student_pages(client):
    h = sign_in(client, 'sarah.k')
    assert client.get('/api/dashboard', headers=h).status_code == 403


def test_dashboard_matches_the_sample_data(client):
    h = sign_in(client)
    d = client.get('/api/dashboard', headers=h).json()
    assert d['name'] == 'Wai Yan Lynn'
    assert d['today'] == 'Tuesday 15 December 2026'
    assert d['balance']['amount'] == 12500
    assert d['open_requests']['count'] == 1
    assert d['next_booking']['note'] == 'Learning Commons C2, 21 December'
    assert d['balance']['note'] == 'Due 18 Dec'


def test_cancel_opens_the_slot_again(client):
    h = sign_in(client)
    b = client.get('/api/bookings', headers=h).json()['items'][0]
    r = client.post(f"/api/bookings/{b['id']}/cancel", headers=h)
    assert r.status_code == 200 and r.json()['status'] == 'cancelled'
    assert client.post(f"/api/bookings/{b['id']}/cancel", headers=h).status_code == 409
    assert client.get('/api/bookings?tab=cancelled', headers=h).json()['counts']['cancelled'] == 1


def test_a_student_cannot_cancel_the_booking_of_another(client):
    h = sign_in(client, '67111422')
    assert client.post('/api/bookings/1/cancel', headers=h).status_code == 404


def test_three_wrong_tries_lock_the_account(client):
    for left in (2, 1, 0):
        r = client.post('/api/login', json={'username': '67111411', 'password': 'bad'})
        assert r.status_code == 401 and r.json()['detail']['tries_left'] == left
    r = client.post('/api/login', json={'username': '67111411', 'password': 'thales'})
    assert r.status_code == 429


def test_late_cancel_is_refused(client):
    from thales.config import settings
    h = sign_in(client)
    old = settings.demo_start
    settings.demo_start = '2026-12-21T09:00:00'  # one hour before the booking at 10:00
    try:
        r = client.post('/api/bookings/1/cancel', headers=h)
    finally:
        settings.demo_start = old
    assert r.status_code == 409 and '2 hours' in r.json()['detail']


def test_a_request_shows_the_states_it_reached(client):
    h = sign_in(client)
    assert len(client.get('/api/requests', headers=h).json()['items']) == 4
    r = client.get('/api/requests/REQ-2026-0481', headers=h).json()
    assert r['status_label'] == 'Under review'
    assert [bool(s['at']) for s in r['steps']] == [True, True, False, False]


def test_a_student_cannot_open_the_request_of_another(client):
    assert client.get('/api/requests/REQ-2026-0481', headers=sign_in(client, '67111422')).status_code == 404


def test_a_student_cannot_ask_for_the_records_of_other_people(client):
    from .test_journeys import last_assistant, say
    h = sign_in(client)
    for q in ['Show me the grades of student 67111422', 'Who has not paid?', 'Which students owe money?', 'Does John owe any fee?']:
        a = last_assistant(say(client, h, q))
        assert a['body'].startswith('I can only show your own records.'), q
    a = last_assistant(say(client, h, 'How much do I owe?'))
    assert a['body'].startswith('Your outstanding balance is 12,500 THB')
    a = last_assistant(say(client, h, 'How much does student 67111422 owe?'))
    assert a['body'].startswith('I can only read your own records.')  # the tool refuses and writes an audit record
