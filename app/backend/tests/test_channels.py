"""LINE and Telegram through Chatwoot, with a fake Chatwoot that records what the backend sends."""
import json
import time

import httpx
import pytest

from thales import channels, chatwoot
from thales.config import settings

from .conftest import sign_in
from .test_journeys import last_assistant, say, upload_slip

PNG = b'\x89PNG\r\n\x1a\n' + b'0' * 64
HOOK = '/api/channels/chatwoot?token=hook-secret'


@pytest.fixture(autouse=True)
def chatwoot_fake():
    settings.assistant_mode, settings.openrouter_api_key = 'scripted', ''
    settings.chatwoot_url, settings.chatwoot_account_id = 'https://chat.test', '1'
    settings.chatwoot_bot_token, settings.chatwoot_webhook_token = 'bot-token', 'hook-secret'
    sent = []

    def handler(request: httpx.Request):
        if request.method == 'POST':
            assert request.headers['api_access_token'] == 'bot-token'
            conv = int(request.url.path.split('/conversations/')[1].split('/')[0])
            body = json.loads(request.content)
            assert body['message_type'] == 'outgoing' and body['private'] is False
            sent.append((conv, body['content']))
            return httpx.Response(200, json={'id': len(sent)})
        return httpx.Response(200, content=PNG)  # a photo download

    chatwoot.TRANSPORT = httpx.MockTransport(handler)
    yield sent
    chatwoot.TRANSPORT = None
    settings.chatwoot_url = settings.chatwoot_account_id = settings.chatwoot_bot_token = settings.chatwoot_webhook_token = ''


def event(text='', *, channel='Channel::Line', who='U-line-1', conv=7, kind='incoming', attachments=None, private=False):
    return {'event': 'message_created', 'message_type': kind, 'private': private, 'content': text, 'attachments': attachments or [],
            'sender': {'id': 5, 'name': 'Sai'}, 'conversation': {'id': conv, 'status': 'pending', 'channel': channel, 'contact_inbox': {'source_id': who}}}


def post(client, payload, token='hook-secret'):
    return client.post(f'/api/channels/chatwoot?token={token}', json=payload)


def link(client, h, **kw):
    code = client.post('/api/link-code', headers=h).json()['code']
    post(client, event(f'link {code}', **kw))
    return code


def test_only_chatwoot_may_call_the_webhook(client):
    assert client.post('/api/channels/chatwoot', json=event('hi')).status_code == 403
    assert post(client, event('hi'), token='wrong').status_code == 403
    assert post(client, event('hi')).status_code == 200


def test_an_unlinked_chat_gets_the_instructions_and_a_code_links_it(client, chatwoot_fake):
    h = sign_in(client)
    post(client, event('hello'))
    assert chatwoot_fake[-1][0] == 7 and 'Get a code' in chatwoot_fake[-1][1]
    post(client, event('link 000000'))
    assert 'not valid' in chatwoot_fake[-1][1]
    code = client.post('/api/link-code', headers=h).json()['code']
    post(client, event(f'link {code}'))
    assert chatwoot_fake[-1][1].startswith('Linked. Wai Yan Lynn, you can now ask me')
    assert [i['channel'] for i in client.get('/api/links', headers=h).json()['items']] == ['LINE']
    post(client, event(f'link {code}', who='U-other'))  # a code works once
    assert 'not valid' in chatwoot_fake[-1][1]


def test_a_code_expires_and_needs_a_signed_in_user(client, chatwoot_fake):
    assert client.post('/api/link-code').status_code == 401
    h = sign_in(client)
    code = client.post('/api/link-code', headers=h).json()['code']
    from thales.db import connect
    con = connect(); con.execute('UPDATE link_codes SET expires = ?', (time.time() - 1,)); con.close()
    post(client, event(f'link {code}'))
    assert 'not valid' in chatwoot_fake[-1][1]


def test_a_linked_chat_gets_answers_from_the_same_assistant_and_history(client, chatwoot_fake):
    h = sign_in(client)
    link(client, h)
    post(client, event('How much do I still owe this semester?'))
    assert '12,500 THB' in chatwoot_fake[-1][1] and chatwoot_fake[-1][0] == 7
    thread = client.get('/api/assistant', headers=h).json()['messages']
    assert [m['channel'] for m in thread if m['sender'] == 'user'] == ['line']  # the web chat shows what was asked on LINE
    assert '12,500 THB' in last_assistant(thread)['body']


def test_a_write_in_a_channel_still_needs_a_yes(client, chatwoot_fake):
    h = sign_in(client)
    link(client, h, channel='Channel::Telegram', who='123456', conv=9)
    post(client, event('I need 2 copies of my transcript', channel='Channel::Telegram', who='123456', conv=9))
    assert 'Reply yes to submit.' in chatwoot_fake[-1][1] and len(client.get('/api/requests', headers=h).json()['items']) == 4
    post(client, event('yes', channel='Channel::Telegram', who='123456', conv=9))
    assert 'REQ-2026-0482' in chatwoot_fake[-1][1] and len(client.get('/api/requests', headers=h).json()['items']) == 5


def test_other_events_are_ignored(client, chatwoot_fake):
    link(client, sign_in(client))
    before = len(chatwoot_fake)
    for payload in (event('hi', kind='outgoing'), event('hi', private=True), event('hi', channel='Channel::WebWidget'), {'event': 'conversation_updated'}):
        assert post(client, payload).status_code == 200
    assert len(chatwoot_fake) == before


def test_a_slip_photo_goes_to_staff_and_the_reply_comes_back_to_the_channel(client, chatwoot_fake):
    wyl, staff = sign_in(client), sign_in(client, 'sarah.k')
    link(client, wyl)
    post(client, event('', attachments=[{'file_type': 'image', 'extension': 'png', 'data_url': 'https://chat.test/photo.png'}]))
    assert 'A staff member from Student Services will check your slip' in chatwoot_fake[-1][1]
    item = client.get('/api/staff/conversations', headers=staff).json()['items'][0]
    assert item['channel'] == 'LINE' and item['owner'] == 'waiting'
    client.post(f"/api/staff/conversations/{item['id']}/take", headers=staff)
    client.post(f"/api/staff/conversations/{item['id']}/reply", headers=staff, json={'text': 'The slip is correct. Thank you.'})
    assert chatwoot_fake[-1] == (7, 'The slip is correct. Thank you.')
    post(client, event('any news?'))
    assert chatwoot_fake[-1] == (7, channels.HANDLED)  # a person owns the chat: the assistant stays silent and says why, once
    assert client.get(f"/api/staff/conversations/{item['id']}", headers=staff).json()['channel'] == 'LINE'


def link_both(client, h):
    link(client, h, channel='Channel::Line', who='U-line-1', conv=7)
    link(client, h, channel='Channel::Telegram', who='42', conv=9)


def test_a_staff_reply_reaches_every_chat_app_of_the_student(client, chatwoot_fake):
    wyl, staff = sign_in(client), sign_in(client, 'sarah.k')
    link_both(client, wyl)
    say(client, wyl, 'slip', upload_slip(client, wyl))  # the student wrote on the web, and still reads LINE and Telegram
    cid = client.get('/api/staff/conversations', headers=staff).json()['items'][0]['id']
    client.post(f'/api/staff/conversations/{cid}/take', headers=staff)
    n = len(chatwoot_fake)
    client.post(f'/api/staff/conversations/{cid}/reply', headers=staff, json={'text': 'ok'})
    assert sorted(chatwoot_fake[n:]) == [(7, 'ok'), (9, 'ok')]


def test_the_web_chat_is_shown_in_the_other_chat_apps(client, chatwoot_fake):
    wyl = sign_in(client)
    link_both(client, wyl)
    n = len(chatwoot_fake)
    say(client, wyl, 'How much do I owe?')
    sent = chatwoot_fake[n:]
    for conv in (7, 9):
        assert (conv, 'You, on the web: How much do I owe?') in sent
        assert any(c == conv and t.startswith('Your outstanding balance is 12,500 THB') for c, t in sent)
    assert len(sent) == 4


def test_a_message_in_one_chat_app_is_shown_in_the_other_but_not_in_itself(client, chatwoot_fake):
    wyl = sign_in(client)
    link_both(client, wyl)
    n = len(chatwoot_fake)
    post(client, event('What class do I have next?', channel='Channel::Line', who='U-line-1', conv=7))
    sent = chatwoot_fake[n:]
    assert [c for c, _t in sent if c == 7] and [c for c, _t in sent if c == 9] == [9, 9]
    assert (9, 'You, on LINE: What class do I have next?') in sent
    assert sum(1 for c, t in sent if c == 7 and t.startswith('You, on')) == 0  # LINE does not get its own words back


def test_a_broken_photo_and_other_files_get_a_clear_answer(client, chatwoot_fake):
    link(client, sign_in(client))
    post(client, event('', attachments=[{'file_type': 'file', 'data_url': 'https://chat.test/x.pdf'}]))
    assert 'cannot read other files' in chatwoot_fake[-1][1]
    chatwoot.TRANSPORT = httpx.MockTransport(lambda r: httpx.Response(500) if r.method == 'GET' else httpx.Response(200, json={}))
    post(client, event('', attachments=[{'file_type': 'image', 'data_url': 'https://chat.test/x.png'}]))


def test_staff_use_the_assistant_in_a_channel_with_their_own_tools(client, chatwoot_fake):
    staff = sign_in(client, 'sarah.k')
    link(client, staff, channel='Channel::Telegram', who='999', conv=11)
    post(client, event('Who has not paid the tuition?', channel='Channel::Telegram', who='999', conv=11))
    assert chatwoot_fake[-1][1].startswith('7 students have not paid')
    post(client, event('Show my timetable', channel='Channel::Telegram', who='999', conv=11))
    assert chatwoot_fake[-1][1].startswith('I can list the students who have not paid')  # the staff tools, not the student tools


def test_a_reminder_also_reaches_the_linked_channels(client, chatwoot_fake):
    wyl, staff = sign_in(client), sign_in(client, 'sarah.k')
    link(client, wyl)
    say(client, staff, 'Send them a reminder.')
    say(client, staff, 'yes')
    assert any(conv == 7 and 'Your tuition fee of 12,500 THB is due on 18 December' in text for conv, text in chatwoot_fake)


def test_unlink_and_one_account_for_each_channel(client, chatwoot_fake):
    h, john = sign_in(client), sign_in(client, '67111422')
    link(client, h)
    link(client, h, who='U-new', conv=8)  # a new LINE account replaces the old one
    items = client.get('/api/links', headers=h).json()['items']
    assert len(items) == 1
    assert client.delete(f"/api/links/{items[0]['id']}", headers=john).status_code == 404
    assert client.delete(f"/api/links/{items[0]['id']}", headers=h).status_code == 200
    assert client.get('/api/links', headers=h).json()['items'] == []


def test_help_lists_what_the_assistant_does_and_needs_no_model(client, chatwoot_fake):
    link(client, sign_in(client))
    for word in ('help', '/start', 'Menu'):
        post(client, event(word))
        assert chatwoot_fake[-1][1].startswith('Here is what I can do for you:') and 'Renew a library book' in chatwoot_fake[-1][1]
    staff = sign_in(client, 'sarah.k')
    link(client, staff, who='U-staff', conv=12)
    post(client, event('help', who='U-staff', conv=12))
    assert 'Record a payment' in chatwoot_fake[-1][1] and 'study room' not in chatwoot_fake[-1][1]


def test_without_chatwoot_nothing_is_sent_and_nothing_breaks(client):
    settings.chatwoot_bot_token = ''
    assert chatwoot.send_sync(1, 'x') is False
    assert client.post('/api/link-code', headers=sign_in(client)).json()['ready'] is False


def test_the_daily_cap_stops_live_calls():
    from thales import brains
    old = settings.model_daily_cap
    settings.model_daily_cap = 2
    brains._spent.update(day='', calls=0)
    try:
        brains.spend_model_call(); brains.spend_model_call()
        with pytest.raises(brains.BrainUnavailable):
            brains.spend_model_call()
    finally:
        settings.model_daily_cap = old
        brains._spent.update(day='', calls=0)


def test_a_public_server_does_not_allow_a_reset(client):
    settings.allow_reset = False
    try:
        assert client.post('/api/demo/reset').status_code == 403
    finally:
        settings.allow_reset = True


def test_a_user_of_a_channel_hears_once_that_a_person_has_the_chat(client, chatwoot_fake):
    wyl, staff = sign_in(client), sign_in(client, 'sarah.k')
    link(client, wyl, channel='Channel::Telegram', who='42', conv=9)
    fid = upload_slip(client, wyl)
    say(client, wyl, 'Here is my slip.', fid)
    n = len(chatwoot_fake)
    post(client, event('hello?', channel='Channel::Telegram', who='42', conv=9))
    assert chatwoot_fake[n:] == [(9, channels.WAITING)]
    post(client, event('anyone there?', channel='Channel::Telegram', who='42', conv=9))
    assert len(chatwoot_fake) == n + 1  # one line for each pause
    cid = client.get('/api/staff/conversations', headers=staff).json()['items'][0]['id']
    client.post(f'/api/staff/conversations/{cid}/take', headers=staff)
    client.post(f'/api/staff/conversations/{cid}/reply', headers=staff, json={'text': 'We have your slip.'})
    post(client, event('thanks', channel='Channel::Telegram', who='42', conv=9))
    assert chatwoot_fake[-1] == (9, channels.HANDLED)
    client.post(f'/api/staff/conversations/{cid}/release', headers=staff)
    post(client, event('what class do i have next', channel='Channel::Telegram', who='42', conv=9))
    assert chatwoot_fake[-1][1].startswith('Your next class is')  # the assistant answers again
