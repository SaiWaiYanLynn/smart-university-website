"""What an operator and a student need on a live server: links in notifications, a secret reset, and an upgrade that keeps the data."""
from thales import db as database
from thales.config import settings

from .conftest import sign_in
from .test_channels import chatwoot_fake, event, link, post  # noqa: F401 (the fixture)
from .test_journeys import last_assistant, say


def test_every_notification_opens_the_page_that_it_is_about(client):
    h = sign_in(client)
    say(client, h, 'I need 2 copies of my transcript')
    say(client, h, 'yes')
    say(client, h, 'Please renew Clean Architecture')
    say(client, h, 'yes')
    items = client.get('/api/notifications', headers=h).json()['items']
    pairs = {(i['title'], i['link']) for i in items}
    assert ('Request submitted', '/requests/REQ-2026-0482') in pairs and ('Loan renewed', '/library') in pairs
    assert ('Your request is under review', '/requests/REQ-2026-0481') in pairs and ('Request submitted', '/requests/REQ-2026-0481') in pairs
    staff = sign_in(client, 'siriporn.k')
    client.post('/api/staff/requests/REQ-2026-0482/advance', headers=staff, json={'expected': 'submitted'})
    assert client.get('/api/notifications', headers=h).json()['items'][0]['link'] == '/requests/REQ-2026-0482'


def test_a_booking_notification_opens_the_booking(client):
    h = sign_in(client)
    slot = next(s for r in client.get('/api/rooms?date=2026-12-17', headers=h).json()['rooms'] if r['id'] == 'B2' for s in r['slots'] if s['start'] == '13:00')
    booked = client.post('/api/bookings', headers=h, json={'slot_id': slot['slot_id'], 'people': 4}).json()
    assert client.get('/api/notifications', headers=h).json()['items'][0]['link'] == f"/bookings/{booked['id']}"


def test_one_notification_is_marked_as_read_and_only_by_its_owner(client):
    h, john = sign_in(client), sign_in(client, '67111422')
    first = client.get('/api/notifications', headers=h).json()
    unread = next(i for i in first['items'] if not i['read'])
    assert client.post(f"/api/notifications/{unread['id']}/read", headers=john).status_code == 404
    assert client.post(f"/api/notifications/{unread['id']}/read", headers=h).status_code == 200
    assert client.get('/api/notifications', headers=h).json()['unread'] == first['unread'] - 1


def test_a_secret_key_allows_a_reset_on_a_server_that_refuses_them(client):
    settings.allow_reset, settings.reset_key = False, 'reset-secret'
    try:
        assert client.post('/api/demo/reset').status_code == 403
        assert client.post('/api/demo/reset', headers={'X-Reset-Key': 'wrong'}).status_code == 403
        assert client.post('/api/demo/reset', headers={'X-Reset-Key': 'reset-secret'}).status_code == 200
        settings.reset_key = ''
        assert client.post('/api/demo/reset', headers={'X-Reset-Key': ''}).status_code == 403  # no key set means no key works
    finally:
        settings.allow_reset, settings.reset_key = True, ''


def test_a_reset_puts_the_sample_data_back_but_keeps_the_linked_chat_apps(client, chatwoot_fake):
    h = sign_in(client)
    link(client, h)
    say(client, h, 'I need a transcript')
    say(client, h, 'yes')
    assert len(client.get('/api/requests', headers=sign_in(client)).json()['items']) == 5
    client.post('/api/demo/reset')
    h = sign_in(client)
    assert len(client.get('/api/requests', headers=h).json()['items']) == 4  # the data is back at its start
    assert [i['channel'] for i in client.get('/api/links', headers=h).json()['items']] == ['LINE']
    post(client, event('How much do I owe?'))
    assert '12,500 THB' in chatwoot_fake[-1][1]  # the chat still belongs to the student


def test_an_upgrade_that_only_adds_a_column_keeps_every_row(tmp_path):
    settings.db_path = str(tmp_path / 'old.db')
    con = database.connect()
    con.executescript(database.SCHEMA.replace(", link TEXT NOT NULL DEFAULT ''", ''))  # the database as version 9 made it
    con.execute("INSERT INTO users VALUES ('u_x','Old Student','student','x@thales.example','thales','1','1','ICT',1,NULL,'OS')")
    con.execute("INSERT INTO notifications (user_id, title, body, created_at) VALUES ('u_x','Old','Kept','2026-12-01T09:00:00')")
    con.execute('PRAGMA user_version = 9')
    con.close()
    database.init()
    con = database.connect()
    assert con.execute('PRAGMA user_version').fetchone()[0] == database.SCHEMA_VERSION
    row = con.execute('SELECT title, link FROM notifications').fetchone()
    assert (row['title'], row['link']) == ('Old', '') and con.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 1
    con.close()
