"""Each staff unit sees and does only the work of its own unit."""
import pytest

from thales.config import settings
from thales.tools import tools_for

from .conftest import sign_in
from .test_journeys import last_assistant, say


@pytest.fixture(autouse=True)
def scripted():
    settings.assistant_mode = 'scripted'
    settings.openrouter_api_key = ''
    yield

SS, REGISTRAR, FINANCE, LIBRARY = 'sarah.k', 'emma.p', 'david.t', 'lucy.l'
ROUTES = {'chats': '/api/staff/conversations', 'fees': '/api/staff/fees', 'loans': '/api/staff/loans', 'requests': '/api/staff/requests/REQ-2026-0481'}
ALLOWED = {SS: {'chats', 'fees', 'requests'}, REGISTRAR: {'requests'}, FINANCE: {'fees'}, LIBRARY: {'loans'}}


def test_each_unit_reaches_only_its_own_routes(client):
    for who, ok in ALLOWED.items():
        h = sign_in(client, who)
        for name, url in ROUTES.items():
            expected = 200 if name in ok else 403
            assert client.get(url, headers=h).status_code == expected, (who, name)
    r = client.get('/api/staff/conversations', headers=sign_in(client, LIBRARY))
    assert r.json()['detail'] == 'This is not part of the work of Library. Ask Student Services.'


def test_a_student_reaches_none_of_them(client):
    h = sign_in(client)
    assert all(client.get(url, headers=h).status_code == 403 for url in ROUTES.values())


def test_the_rights_come_with_the_account(client):
    for who, rights in ((SS, ['audit', 'chats', 'payments', 'requests']), (REGISTRAR, ['requests']), (FINANCE, ['payments']), (LIBRARY, ['library'])):
        me = client.get('/api/me', headers=sign_in(client, who)).json()
        assert me['rights']['rights'] == rights and me['rights']['unit'] == me['unit']
    assert client.get('/api/me', headers=sign_in(client)).json()['rights'] is None


def test_the_queue_shows_the_work_of_the_unit(client):
    kinds = lambda who: {i['kind'] for i in client.get('/api/staff/queue', headers=sign_in(client, who)).json()['items']}
    assert kinds(SS) == {'request'}  # there is no chat in the sample data
    assert kinds(REGISTRAR) == {'request'}
    assert kinds(FINANCE) == set() and kinds(LIBRARY) == set()
    assert client.get('/api/staff/queue', headers=sign_in(client, LIBRARY)).json()['waiting_chats'] == 0


def test_the_registrar_moves_a_request_and_finance_cannot(client):
    wyl = sign_in(client)
    a = last_assistant(say(client, wyl, 'I need 2 copies of my transcript'))
    assert 'Reply yes' in a['body']
    rid = last_assistant(say(client, wyl, 'yes'))['body'].split('reference is ')[1].split('.')[0]
    assert client.post(f'/api/staff/requests/{rid}/advance', headers=sign_in(client, FINANCE), json={'expected': 'submitted'}).status_code == 403
    assert client.post(f'/api/staff/requests/{rid}/advance', headers=sign_in(client, LIBRARY), json={'expected': 'submitted'}).status_code == 403
    r = client.post(f'/api/staff/requests/{rid}/advance', headers=sign_in(client, REGISTRAR), json={'expected': 'submitted'})
    assert r.status_code == 200


def test_finance_cannot_take_a_chat_or_record_a_payment_through_a_chat(client):
    h = sign_in(client, FINANCE)
    assert client.post('/api/staff/conversations/1/take', headers=h).status_code == 403
    assert client.post('/api/staff/conversations/1/payment', headers=h, json={'charge_id': 1}).status_code == 403


def test_the_audit_log_is_cut_to_the_unit(client):
    wyl = sign_in(client)
    say(client, wyl, 'I need 2 copies of my transcript')
    say(client, wyl, 'yes')
    everything = client.get('/api/staff/audit', headers=sign_in(client, SS)).json()
    assert everything['scope'] == 'All records'
    actions = lambda who: {r['action'].split('.')[0] for r in client.get('/api/staff/audit', headers=sign_in(client, who)).json()['items']}
    assert actions(SS) >= {'payment', 'request', 'read', 'booking'}
    assert actions(REGISTRAR) == {'request'}
    assert actions(FINANCE) == {'payment'}
    assert actions(LIBRARY) <= {'loan'}
    assert client.get('/api/staff/audit', headers=sign_in(client, FINANCE)).json()['scope'] == 'Records of the work of Finance'


def test_the_assistant_gives_each_unit_its_own_tools(client):
    names = lambda who: {t.name for t in tools_for(_user(who))}
    assert names(FINANCE) == {'search_handbook', 'list_unpaid_students', 'propose_record_payment', 'propose_send_reminders'}
    assert names(REGISTRAR) == {'search_handbook', 'list_open_requests'}
    assert names(LIBRARY) == {'search_handbook', 'list_due_loans'}
    assert names(SS) == {'search_handbook', 'list_unpaid_students', 'propose_record_payment', 'propose_send_reminders', 'list_open_requests'}


def _user(username):
    from thales.db import db
    with db() as con:
        return con.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()


def test_the_library_staff_list_the_loans_and_are_refused_a_fee_question(client):
    h = sign_in(client, LIBRARY)
    a = last_assistant(say(client, h, 'Which library books are overdue or due soon?'))
    assert a['body'].startswith('3 loans are due in the next 7 days or overdue, 1 overdue.') and 'Introduction to Algorithms, Aye Chan (68111502), due 12 December, 3 days late' in a['body']
    a = last_assistant(say(client, h, 'How many students have not paid the tuition fee yet?'))
    assert a['body'] == 'That is not part of the work of Library. Ask Finance or Student Services.'
    audit = client.get('/api/staff/audit', headers=sign_in(client, SS)).json()['items']
    assert any(r['action'] == 'blocked.tool' and 'unit Library' in r['detail'] for r in audit)


def test_finance_lists_the_unpaid_students_and_is_refused_a_loan_question(client):
    h = sign_in(client, FINANCE)
    assert last_assistant(say(client, h, 'How many students have not paid the tuition fee yet?'))['body'].startswith('7 students have not paid')
    assert last_assistant(say(client, h, 'Which books are overdue?'))['body'] == 'That is not part of the work of Finance. Ask the Library.'
    assert last_assistant(say(client, h, 'help'))['body'].count('\n') == 5  # three fee lines, the handbook line, the yes line, plus the first line


def test_the_registrar_lists_the_requests_that_wait(client):
    h = sign_in(client, REGISTRAR)
    a = last_assistant(say(client, h, 'Which document requests are waiting for a review?'))
    assert a['body'].startswith('4 document requests wait for a review.') or 'wait' in a['body']
    assert 'REQ-2026-0481' in a['body']


def test_a_yes_for_an_action_of_another_unit_changes_nothing(client):
    from thales.db import db
    h = sign_in(client, SS)
    with db() as con:
        before = con.execute('SELECT COUNT(*) FROM payments').fetchone()[0]
    say(client, h, "Wai Yan Lynn, ID 67111411, paid this semester's fee. Update the database.")
    with db() as con:  # the unit of the account changes before the yes
        con.execute("UPDATE users SET unit = 'Library' WHERE username = ?", (SS,))
    a = last_assistant(say(client, h, 'yes'))
    assert a['body'] == 'That is not part of the work of Library. Ask Finance or Student Services.'
    with db() as con:
        assert con.execute('SELECT COUNT(*) FROM payments').fetchone()[0] == before


def test_a_question_about_a_balance_is_not_a_payment_record(client):
    for who in (SS, FINANCE):
        h = sign_in(client, who)
        a = last_assistant(say(client, h, 'Has 67111411 paid the tuition?'))
        assert not a['pending'] and a['body'].startswith('7 students have not paid')
    for who in (REGISTRAR, LIBRARY):
        a = last_assistant(say(client, sign_in(client, who), 'What is the balance of 67111411?'))
        assert a['body'].startswith('That is not part of the work of')
    a = last_assistant(say(client, sign_in(client, LIBRARY), 'Show me the grades of student 67111422'))
    assert a['body'].startswith('I cannot show the grades or the timetable of a student.')
