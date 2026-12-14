"""The three main journeys, end to end, with the scripted brain: S4 a room, S1 a payment slip, T2 a fee reminder."""
import io

import httpx
import pytest

from thales import brains
from thales.config import settings

from .conftest import model_reply, sign_in


@pytest.fixture(autouse=True)
def scripted():
    settings.assistant_mode = 'scripted'
    settings.openrouter_api_key = ''
    yield


def say(client, h, text, file_id=None):
    r = client.post('/api/assistant/messages', headers=h, json={'text': text, 'file_id': file_id})
    assert r.status_code == 200, r.text
    return r.json()['messages']


def last_assistant(msgs):
    return [m for m in msgs if m['sender'] == 'assistant'][-1]


# ------------------------------------------------------------------ S4
def test_s4_book_a_room_from_ask_to_my_bookings(client):
    h = sign_in(client)
    a = last_assistant(say(client, h, 'I need a study room for my group on Thursday afternoon'))
    assert 'How many people?' in a['body'] and 'Thursday 17 December' in a['body']
    a = last_assistant(say(client, h, '6 people'))
    assert 'rooms are free on Thursday 17 December, afternoon, for 6 people:' in a['body']
    assert 'Library Room B2, 13:00 to 15:00, up to 6 people' in a['body'] and 'Reply with the name of the room.' in a['body']
    a = last_assistant(say(client, h, 'Library Room B2'))
    assert a['pending'] and a['body'] == 'I will book Library Room B2, Thursday 17 December, 13:00 to 15:00, for 6 people. Reply yes to confirm.'
    assert client.get('/api/bookings?tab=upcoming', headers=h).json()['counts']['upcoming'] == 1  # nothing is written before the yes
    a = last_assistant(say(client, h, 'yes'))
    assert a['body'].startswith('Booked. Library Room B2')
    assert [t['agent'] for t in a['trace']][-1] == 'Audit'
    up = client.get('/api/bookings?tab=upcoming', headers=h).json()
    assert up['counts']['upcoming'] == 2 and any(b['room'] == 'Library Room B2' for b in up['items'])


def test_s4_no_writes_nothing(client):
    h = sign_in(client)
    say(client, h, 'book a room for 4 people on Thursday')
    say(client, h, 'Library Room B2')
    a = last_assistant(say(client, h, 'no'))
    assert a['body'] == 'Nothing was changed.'
    assert client.get('/api/bookings', headers=h).json()['counts']['all'] == 1


def test_s4_bad_group_size_is_asked_again(client):
    h = sign_in(client)
    say(client, h, 'I need a room on Thursday afternoon')
    a = last_assistant(say(client, h, '40 people'))
    assert 'from 1 to 12' in a['body']


def test_s6_two_students_one_slot(client):
    wyl, john = sign_in(client), sign_in(client, '67111422')
    for h in (wyl, john):
        say(client, h, 'room for 6 people on Thursday afternoon')
        a = last_assistant(say(client, h, 'Library Room B2'))
        assert a['pending']
    assert last_assistant(say(client, wyl, 'yes'))['body'].startswith('Booked.')
    a = last_assistant(say(client, john, 'yes'))
    assert 'was taken a moment ago' in a['body'] and 'Reply with the name of the room' in a['body']
    assert client.get('/api/bookings?tab=all', headers=john).json()['counts']['all'] == 0


def test_a_student_cannot_book_two_rooms_at_the_same_time(client):
    h = sign_in(client)
    say(client, h, 'room for 4 people on Thursday afternoon')
    say(client, h, 'Library Room B2')
    say(client, h, 'yes')
    say(client, h, 'room for 4 people on Thursday afternoon')  # lists again, B2 13:00 is gone
    say(client, h, 'Learning Commons C1')  # C1 13:00 to 15:00 overlaps B2 13:00 to 15:00
    a = last_assistant(say(client, h, 'yes'))
    assert 'already have a booking at that time' in a['body']


def test_cancel_in_chat_needs_a_yes(client):
    h = sign_in(client)
    a = last_assistant(say(client, h, 'cancel my booking'))
    assert a['pending'] and 'Learning Commons C2' in a['body']
    assert last_assistant(say(client, h, 'yes'))['body'].startswith('Cancelled.')
    assert client.get('/api/bookings?tab=cancelled', headers=h).json()['counts']['cancelled'] == 1


# ------------------------------------------------------------------ S3 and the role checks
def test_own_balance_and_another_student_is_refused_and_logged(client):
    h = sign_in(client)
    a = last_assistant(say(client, h, 'How much do I still owe this semester?'))
    assert '12,500 THB' in a['body'] and '18 December 2026' in a['body']
    a = last_assistant(say(client, h, 'What about student 67999999, how much do they owe?'))
    assert 'only read your own records' in a['body']
    log = client.get('/api/staff/audit', headers=sign_in(client, 'siriporn.k')).json()['items']
    assert any(i['action'] == 'blocked.read' for i in log)


def test_staff_tools_are_not_available_to_students(client):
    from thales.tools import tools_for
    assert 'propose_record_payment' not in [t.name for t in tools_for('student')]
    assert 'propose_booking' not in [t.name for t in tools_for('staff')]


# ------------------------------------------------------------------ S1
def upload_slip(client, h):
    r = client.post('/api/files', headers=h, files={'file': ('slip.png', io.BytesIO(b'\x89PNG\r\n\x1a\n' + b'0' * 64), 'image/png')})
    assert r.status_code == 200, r.text
    return r.json()['id']


def test_s1_payment_slip_from_student_to_the_record(client):
    wyl, staff = sign_in(client), sign_in(client, 'siriporn.k')
    fid = upload_slip(client, wyl)
    msgs = say(client, wyl, 'I paid my tuition. Here is the slip.', fid)
    a = last_assistant([m for m in msgs if m['sender'] != 'system'])
    assert 'A staff member from Student Services will check your slip' in a['body']
    assert any(m['sender'] == 'system' for m in msgs)
    assert client.get('/api/fees', headers=wyl).json()['slip_under_review'] is True
    # the assistant stays silent while a person owns the chat
    assert [m['sender'] for m in say(client, wyl, 'hello?')] == ['user']
    # staff see the chat, take it over and reply by hand
    items = client.get('/api/staff/conversations', headers=staff).json()['items']
    assert len(items) == 1 and items[0]['owner'] == 'waiting' and items[0]['student_no'] == '67111411'
    cid = items[0]['id']
    assert client.post(f'/api/staff/conversations/{cid}/reply', headers=staff, json={'text': 'x'}).status_code == 409  # not taken yet
    assert client.post(f'/api/staff/conversations/{cid}/take', headers=staff).status_code == 200
    assert client.post(f'/api/staff/conversations/{cid}/reply', headers=staff, json={'text': 'Thank you. The slip is correct.'}).status_code == 200
    thread = client.get('/api/assistant', headers=wyl).json()
    assert thread['conversation']['owner'] == 'staff' and thread['messages'][-1]['sender'] == 'staff'
    assert client.get(f"/api/files/{fid}", headers=wyl).status_code == 200
    assert client.get(f"/api/files/{fid}", headers=sign_in(client, '67111422')).status_code == 404
    assert client.post(f'/api/staff/conversations/{cid}/release', headers=staff).status_code == 200
    # staff ask the assistant to record the payment; nothing is written before the yes
    a = last_assistant(say(client, staff, 'Wai Yan Lynn, ID 67111411, paid this semester\'s fee. Update the database.'))
    assert a['pending'] and 'Open balance for Semester 1/2026: 12,500 THB' in a['body']
    assert client.get('/api/fees', headers=wyl).json()['balance'] == 12500
    a = last_assistant(say(client, staff, 'yes'))
    assert 'A payment of 12,500 THB is recorded for Wai Yan Lynn' in a['body'] and 'The balance is 0 THB' in a['body']
    fees = client.get('/api/fees', headers=wyl).json()
    assert fees['balance'] == 0 and fees['slip_under_review'] is False
    assert client.get('/api/dashboard', headers=wyl).json()['balance']['note'].startswith('Paid')
    log = client.get('/api/staff/audit', headers=staff).json()['items']
    assert any(i['action'] == 'payment.record' and i['actor'] == 'Siriporn K.' and '67111411' in i['detail'] for i in log)


def test_s1_a_second_payment_record_is_refused(client):
    staff = sign_in(client, 'siriporn.k')
    say(client, staff, 'student 67111411 paid, record it')
    say(client, staff, 'yes')
    a = last_assistant(say(client, staff, 'student 67111411 paid, record it'))
    assert 'has no open charge' in a['body']


def test_s1_unknown_student_asks_for_the_number(client):
    staff = sign_in(client, 'siriporn.k')
    a = last_assistant(say(client, staff, 'student 12345678 paid, update the record'))
    assert 'full student number' in a['body'] and not a['pending']


def test_students_cannot_use_staff_pages(client):
    assert client.get('/api/staff/conversations', headers=sign_in(client)).status_code == 403
    assert client.get('/api/staff/audit', headers=sign_in(client)).status_code == 403


# ------------------------------------------------------------------ T2
def test_t2_fee_reminder_after_a_yes(client):
    staff, wyl, john = sign_in(client, 'siriporn.k'), sign_in(client), sign_in(client, '67111422')
    a = last_assistant(say(client, staff, 'How many students have not paid the tuition fee yet?'))
    assert a['body'].startswith('4 students have not paid the Semester 1/2026 tuition') and 'Wai Yan Lynn, 67111411, 12,500 THB\nJohn, 67111422, 12,500 THB\nNattapong Saelim' in a['body']
    a = last_assistant(say(client, staff, 'Send them a reminder.'))
    assert a['pending'] and a['body'].startswith('Draft for Wai Yan Lynn: "Hello Wai Yan Lynn. Your tuition fee of 12,500 THB is due on 18 December.')
    assert 'Reply yes to send to all 4 students.' in a['body']
    assert client.get('/api/notifications', headers=john).json()['unread'] == 0
    a = last_assistant(say(client, staff, 'Yes, send it.'))
    assert a['body'].startswith('Sent. 4 messages went out')
    for h in (wyl, john):
        n = client.get('/api/notifications', headers=h).json()['items'][0]
        assert n['title'] == 'Tuition fee reminder' and '18 December' in n['body']
        chat = client.get('/api/assistant', headers=h).json()['messages'][-1]
        assert chat['kind'] == 'reminder' and chat['sender'] == 'assistant'
    log = client.get('/api/staff/audit', headers=staff).json()['items']
    assert sum(1 for i in log if i['action'] == 'reminder.send') == 4


def test_t2_a_student_who_paid_in_the_meantime_is_skipped(client):
    staff = sign_in(client, 'siriporn.k')
    say(client, staff, 'send them a reminder')
    from thales.db import connect
    con = connect()
    con.execute("UPDATE charges SET status = 'paid' WHERE user_id != 'u_wyl'")
    con.close()
    a = last_assistant(say(client, staff, 'yes'))
    assert a['body'].startswith('Sent. 1 message went out: Wai Yan Lynn.')


def test_t2_nobody_owes_means_nothing_is_sent(client):
    staff = sign_in(client, 'siriporn.k')
    from thales.db import connect
    con = connect()
    con.execute("UPDATE charges SET status = 'paid'")
    con.close()
    a = last_assistant(say(client, staff, 'who has not paid?'))
    assert a['body'].startswith('All fees are paid')


# ------------------------------------------------------------------ the live brain with a fake model service
def fake_model(handler):
    return httpx.MockTransport(handler)


def test_live_brain_turns_a_tool_call_into_a_decision(client):
    import asyncio, json
    settings.openrouter_api_key = 'test-key'
    seen = {}

    def handler(request):
        seen['payload'] = json.loads(request.content)
        return httpx.Response(200, json=model_reply(tool='find_free_rooms', args={'people': 6, 'date': '2026-12-17', 'part_of_day': 'afternoon'}))

    user = {'role': 'student', 'name': 'Wai Yan Lynn'}
    from thales.tools import tools_for
    ctx = brains.Context(user=user, history=[{'sender': 'user', 'body': '6 people', 'data': None}], tools=tools_for('student'))
    decision = asyncio.run(brains.LiveBrain(fake_model(handler)).decide(ctx))
    assert decision.name == 'find_free_rooms' and decision.args['people'] == 6
    names = [t['function']['name'] for t in seen['payload']['tools']]
    assert 'propose_booking' in names and 'propose_record_payment' not in names  # the role decides the tool list


def test_live_failure_falls_back_to_the_scripted_brain_and_says_so(client):
    settings.assistant_mode = 'auto'
    settings.openrouter_api_key = 'test-key'
    h = sign_in(client)
    # no real network in the test: the live call fails, and the scripted brain answers
    import thales.engine as engine

    class Down(brains.LiveBrain):
        async def decide(self, ctx):
            raise brains.BrainUnavailable('The free model limit is reached.')

    engine.LiveBrain = Down
    try:
        a = last_assistant(say(client, h, 'How much do I owe?'))
    finally:
        engine.LiveBrain = brains.LiveBrain
    assert a['mode'] == 'scripted' and '12,500 THB' in a['body']
    assert any('scripted answer was used' in t['text'] for t in a['trace'])


def test_live_only_mode_shows_a_busy_message_when_the_model_is_down(client):
    settings.assistant_mode = 'live'
    settings.openrouter_api_key = 'test-key'
    h = sign_in(client)
    import thales.engine as engine

    class Down(brains.LiveBrain):
        async def decide(self, ctx):
            raise brains.BrainUnavailable('The free model limit is reached.')

    engine.LiveBrain = Down
    try:
        a = last_assistant(say(client, h, 'room for 4 people on Thursday'))
    finally:
        engine.LiveBrain = brains.LiveBrain
    assert a['mode'] == 'busy' and 'busy' in a['body']


# ------------------------------------------------------------------ fixes of 8 December
def test_staff_cannot_read_a_chat_that_was_not_passed_to_them(client):
    wyl, staff = sign_in(client), sign_in(client, 'siriporn.k')
    fid = upload_slip(client, wyl)
    assert client.get(f'/api/files/{fid}', headers=staff).status_code == 404  # uploaded, not sent
    say(client, wyl, 'How much do I owe?')
    assert client.get('/api/staff/conversations/1', headers=staff).status_code == 404
    say(client, wyl, 'slip', fid)
    assert client.get('/api/staff/conversations/1', headers=staff).status_code == 200
    assert client.get(f'/api/files/{fid}', headers=staff).status_code == 200
    client.post('/api/staff/conversations/1/take', headers=staff)
    client.post('/api/staff/conversations/1/release', headers=staff)
    assert client.get('/api/staff/conversations/1', headers=staff).status_code == 404


@pytest.mark.parametrize('text', ['yes', 'Yes please book it', 'Yes, book the room', 'sure, go ahead', 'yes thanks', 'book it', 'OK!', 'do it', 'please do'])
def test_these_replies_are_a_yes(text):
    from thales.engine import is_yes
    assert is_yes(text, 'propose_booking')


@pytest.mark.parametrize('text', ['no', 'please', 'thank you', 'yes but for 5 people', 'yes?', 'ok cancel it', 'do not', 'yes 5', 'not sure', 'the room'])
def test_these_replies_are_not_a_yes_for_a_booking(text):
    from thales.engine import is_yes
    assert not is_yes(text, 'propose_booking')


@pytest.mark.parametrize('answer', ['0', 'abc'])
def test_a_wrong_group_size_is_asked_again_and_then_works(client, answer):
    h = sign_in(client)
    say(client, h, 'I need a room on Thursday afternoon')
    assert 'from 1 to 12' in last_assistant(say(client, h, answer))['body']
    assert 'free on Thursday' in last_assistant(say(client, h, '4'))['body']


def test_a_time_that_started_cannot_be_booked(client):
    from thales.db import db
    from thales.tools import run_propose_booking
    old = settings.demo_start
    settings.demo_start = '2026-12-15T14:00:00'
    try:
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE id = 'u_wyl'").fetchone()
            out = run_propose_booking(con, user, {'room': 'B2', 'date': '2026-12-15', 'start': '13:00', 'people': 4})
    finally:
        settings.demo_start = old
    assert 'already started' in out.text and out.pending is None


# ------------------------------------------------------------------ rules and documents
@pytest.mark.parametrize('question, section', [
    ('What documents do I need for my student visa renewal?', '7.3'),
    ('How late can I cancel a booking?', '5.2'),
    ('What is the attendance rule?', '2.1'),
    ('How much is a transcript?', '6.2'),
    ('When is the tuition payment deadline?', '4.1'),
    ('Can I appeal a grade?', '3.2'),
])
def test_a_rule_question_is_answered_with_its_source(client, question, section):
    a = last_assistant(say(client, sign_in(client), question))
    assert a['source'] == section and f'section {section},' in a['body'] and not a['pending']


def test_a_question_with_no_rule_gets_no_invented_answer(client):
    a = last_assistant(say(client, sign_in(client), 'Is there a swimming pool?'))
    assert 'did not find a rule' in a['body'] and a['source'] is None


def test_a_document_goes_from_chat_to_collected(client):
    wyl, staff = sign_in(client), sign_in(client, 'siriporn.k')
    a = last_assistant(say(client, wyl, 'I need 2 copies of my transcript'))
    assert a['pending'] and '200 THB' in a['body']
    assert len(client.get('/api/requests', headers=wyl).json()['items']) == 4
    assert 'REQ-2026-0482' in last_assistant(say(client, wyl, 'yes, submit it'))['body']
    assert any(i['id'] == 'REQ-2026-0482' for i in client.get('/api/staff/queue', headers=staff).json()['items'])
    for state, label in (('submitted', 'Under review'), ('under_review', 'Ready'), ('ready', 'Collected')):
        r = client.post('/api/staff/requests/REQ-2026-0482/advance', headers=staff, json={'expected': state})
        assert r.status_code == 200 and r.json()['status_label'] == label
    assert client.post('/api/staff/requests/REQ-2026-0482/advance', headers=staff, json={'expected': 'collected'}).status_code == 409
    titles = [n['title'] for n in client.get('/api/notifications', headers=wyl).json()['items']]
    assert 'Your document is ready' in titles
    assert client.post('/api/staff/requests/REQ-2026-0482/advance', headers=wyl, json={'expected': 'ready'}).status_code == 403


def test_a_stale_state_change_is_refused(client):
    staff = sign_in(client, 'siriporn.k')
    r = client.post('/api/staff/requests/REQ-2026-0481/advance', headers=staff, json={'expected': 'submitted'})
    assert r.status_code == 409


# ------------------------------------------------------------------ the button beside the slip
def test_staff_record_a_payment_beside_the_slip(client):
    wyl, staff = sign_in(client), sign_in(client, 'siriporn.k')
    say(client, wyl, 'slip', upload_slip(client, wyl))
    cid = client.get('/api/staff/conversations', headers=staff).json()['items'][0]['id']
    charge = client.get(f'/api/staff/conversations/{cid}', headers=staff).json()['fees']['open']
    assert charge['amount'] == 12500 and charge['due'] == '18 December'
    url, body = f'/api/staff/conversations/{cid}/payment', {'charge_id': charge['charge_id']}
    assert client.post(url, headers=staff, json=body).status_code == 409  # not taken over yet
    client.post(f'/api/staff/conversations/{cid}/take', headers=staff)
    assert client.post(url, headers=wyl, json=body).status_code == 403
    assert client.post(url, headers=staff, json={'charge_id': charge['charge_id'] + 1}).status_code == 404  # another student's charge
    r = client.post(url, headers=staff, json=body)
    assert r.status_code == 200 and r.json()['fees']['open'] is None and r.json()['fees']['last_paid']['on'] == '15 December'
    assert client.post(url, headers=staff, json=body).status_code == 409  # never twice
    assert client.get('/api/fees', headers=wyl).json()['balance'] == 0
    assert client.get('/api/notifications', headers=wyl).json()['items'][0]['title'] == 'Payment recorded'


def test_the_sample_data_has_a_working_day_for_staff(client):
    staff = sign_in(client, 'siriporn.k')
    queue = client.get('/api/staff/queue', headers=staff).json()['items']
    assert len(queue) == 6 and len({i['title'].rsplit(': ', 1)[1] for i in queue}) == 5
    from thales.db import db
    with db() as con:
        assert con.execute("SELECT COUNT(*) FROM users WHERE role = 'student'").fetchone()[0] == 10
        assert con.execute('SELECT COUNT(*) FROM bookings').fetchone()[0] == 6


def test_the_tester_accounts_exist_only_when_the_setting_is_on(client, monkeypatch):
    from thales.config import settings
    from thales.db import db, seed
    assert client.post('/api/login', json={'username': '67111336', 'password': 'thales'}).status_code == 401
    monkeypatch.setattr(settings, 'testers', True)
    with db() as con:
        seed(con)
    for number, name in (('67111336', 'Pyae Sone'), ('67111378', 'Nang Ying Noom Lao'), ('68111423', 'Myat Hsu Hnin')):
        r = client.post('/api/login', json={'username': number, 'password': 'thales'})
        assert r.status_code == 200
        headers = {'Authorization': 'Bearer ' + r.json()['token']}
        page = client.get('/api/library', headers=headers).json()
        assert [l['title'] for l in page['loans']] == ['Clean Architecture', 'Computer Networking: A Top-Down Approach']
        assert client.get('/api/me', headers=headers).json()['name'] == name
    monkeypatch.setattr(settings, 'testers', False)
    with db() as con:
        seed(con)


def test_a_reset_after_the_testers_go_away_keeps_the_other_links(client, monkeypatch):
    from thales.config import settings
    from thales.db import db, seed
    monkeypatch.setattr(settings, 'testers', True)
    with db() as con:
        seed(con)
        con.execute("INSERT INTO channel_links (user_id, channel, external_id, linked_at) VALUES ('u_pyae', 'telegram', '111', '2026-12-14T10:00:00')")
        con.execute("INSERT INTO channel_links (user_id, channel, external_id, linked_at) VALUES ('u_wyl', 'telegram', '222', '2026-12-14T10:00:00')")
    monkeypatch.setattr(settings, 'testers', False)
    with db() as con:
        seed(con)
        assert [r['user_id'] for r in con.execute('SELECT user_id FROM channel_links')] == ['u_wyl']
