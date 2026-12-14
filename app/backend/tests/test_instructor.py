"""The instructor role: classes, attendance, advisees and the absence warning."""
import pytest

from thales.config import settings
from thales.tools import tools_for

from .conftest import sign_in
from .test_journeys import last_assistant, say
from .test_units import _user


@pytest.fixture(autouse=True)
def scripted():
    settings.assistant_mode = 'scripted'
    settings.openrouter_api_key = ''
    yield


ANAN, SUDA = 'dr.adams', 'dr.stone'


def test_the_instructor_has_a_role_and_the_rights_of_it(client):
    me = client.get('/api/me', headers=sign_in(client, ANAN)).json()
    assert me['role'] == 'instructor' and me['name'] == 'Dr. Adams' and me['unit'] == 'ICT Faculty'
    assert me['rights']['rights'] == ['teaching'] and 'Classes of other instructors' in me['rights']['cannot']


def test_each_role_reaches_only_its_own_console(client):
    anan, staff, student = sign_in(client, ANAN), sign_in(client, 'sarah.k'), sign_in(client)
    assert client.get('/api/instructor/overview', headers=anan).status_code == 200
    assert client.get('/api/instructor/overview', headers=staff).status_code == 403
    assert client.get('/api/instructor/overview', headers=student).status_code == 403
    for url in ('/api/staff/queue', '/api/staff/audit', '/api/staff/fees', '/api/dashboard', '/api/library'):
        assert client.get(url, headers=anan).status_code == 403, url


def test_the_overview_shows_the_next_class_and_the_risk(client):
    o = client.get('/api/instructor/overview', headers=sign_in(client, ANAN)).json()
    assert [c['code'] for c in o['classes']] == ['ICT440']
    assert o['next_class']['when'] == 'Today' and o['next_class']['start'] == '13:00' and o['next_class']['room'] == 'Studio 2'
    assert (o['below'], o['limit'], o['advisees'], o['advisee_flags']) == (1, 1, 3, 2)


def test_the_roster_follows_the_80_percent_rule(client):
    c = client.get('/api/instructor/classes/ict440', headers=sign_in(client, ANAN)).json()
    by = {r['name']: r for r in c['roster']}
    assert (by['John']['present'], by['John']['percent'], by['John']['status']) == (9, 75, 'below')
    assert (by['Nattapong Saelim']['present'], by['Nattapong Saelim']['status']) == (10, 'limit')
    assert by['Min Thu']['status'] == 'ok' and len(by['John']['missed_dates']) == 3 and len(c['sessions']) == 12
    assert [r['status'] for r in c['roster']][:2] == ['below', 'limit']  # the students with the most to lose come first


def test_an_instructor_cannot_open_the_class_of_another_instructor(client):
    assert client.get('/api/instructor/classes/ICT402', headers=sign_in(client, ANAN)).status_code == 404
    assert client.get('/api/instructor/classes/ICT402', headers=sign_in(client, SUDA)).status_code == 200
    assert client.get('/api/instructor/classes/ICT999', headers=sign_in(client, SUDA)).status_code == 404
    assert client.post('/api/instructor/classes/ICT402/warn', headers=sign_in(client, ANAN)).status_code == 404


def test_the_warning_reaches_the_students_once_a_day(client):
    anan, john = sign_in(client, ANAN), sign_in(client, '67111422')
    first = client.post('/api/instructor/classes/ICT440/warn', headers=anan).json()
    assert first == {'sent': ['John', 'Nattapong Saelim'], 'skipped': []}
    again = client.post('/api/instructor/classes/ICT440/warn', headers=anan).json()
    assert again == {'sent': [], 'skipped': ['John', 'Nattapong Saelim']}
    note = [n for n in client.get('/api/notifications', headers=john).json()['items'] if n['title'] == 'Absence warning, ICT440']
    assert len(note) == 1 and '9 of 12 classes of Project Studio (75 percent)' in note[0]['body']
    audit = client.get('/api/staff/audit', headers=sign_in(client, 'sarah.k')).json()['items']
    assert [r['action'] for r in audit if r['actor'] == 'Dr. Adams'].count('attendance.warn') == 2
    assert 'attendance.warn' not in {r['action'] for r in client.get('/api/staff/audit', headers=sign_in(client, 'david.t')).json()['items']}


def test_the_advisees_come_with_grades_fees_and_flags(client):
    rows = {r['name']: r for r in client.get('/api/instructor/advisees', headers=sign_in(client, ANAN)).json()['items']}
    assert set(rows) == {'Wai Yan Lynn', 'John', 'Nattapong Saelim'}
    assert rows['Wai Yan Lynn']['gpa'] == 3.43 and rows['Wai Yan Lynn']['owes'] == 12500 and rows['Wai Yan Lynn']['flags'] == []
    assert rows['John']['flags'] == ['ICT440: below 80 percent (75%)', 'ICT402: at the limit (83%)']
    assert rows['Nattapong Saelim']['gpa'] is None  # no grade in the sample data
    assert [r['name'] for r in client.get('/api/instructor/advisees', headers=sign_in(client, SUDA)).json()['items']] == ['Aye Chan', 'Min Thu']


def test_the_assistant_of_the_instructor_reads_and_writes_after_a_yes(client):
    h = sign_in(client, ANAN)
    assert last_assistant(say(client, h, 'What classes do I teach tomorrow?'))['body'] == 'You teach no class tomorrow (Wednesday).'
    assert 'ICT440 Project Studio: Tuesday 13:00 to 16:00, Studio 2, 8 students' in last_assistant(say(client, h, 'What classes do I teach?'))['body']
    a = last_assistant(say(client, h, 'Which students are below 80 percent attendance?'))['body']
    assert 'John, 9 of 12 classes (75 percent)' in a and 'Nattapong Saelim, 10 of 12 classes (83 percent)' in a
    a = last_assistant(say(client, h, 'Send an absence warning to them'))
    assert a['pending'] and 'Reply yes to send to 2 students.' in a['body']
    assert last_assistant(say(client, h, 'no'))['body'] == 'Nothing was changed.'
    assert [n for n in client.get('/api/notifications', headers=sign_in(client, '67111422')).json()['items'] if n['title'].startswith('Absence')] == []  # the no stopped it
    say(client, h, 'Warn them about their absences')
    assert last_assistant(say(client, h, 'yes'))['body'].startswith('Sent. 2 warnings went out.')
    assert last_assistant(say(client, h, 'What is the rule for attendance?'))['body'].endswith('section 2.1, Attendance.')
    assert 'help' not in last_assistant(say(client, h, 'help'))['body'] and 'Send an absence warning after your yes.' in last_assistant(say(client, h, 'help'))['body']


def test_the_instructor_has_only_the_tools_of_the_role(client):
    names = {t.name for t in tools_for(_user(ANAN))}
    assert names == {'search_handbook', 'my_classes', 'class_attendance', 'my_advisees', 'propose_send_absence_warnings'}
    assert 'my_classes' not in {t.name for t in tools_for(_user('sarah.k'))} and 'my_classes' not in {t.name for t in tools_for(_user('67111411'))}


def test_a_fee_question_of_an_instructor_is_not_answered_with_a_rule(client):
    a = last_assistant(say(client, sign_in(client, ANAN), 'How many students have not paid the tuition?'))['body']
    assert a.startswith('I cannot show fees or payments. Fees are handled by Finance and Student Services.')


def test_an_instructor_who_asks_about_fees_hears_that_it_is_not_their_work(client):
    anan = sign_in(client, ANAN)
    for q in ['How much does student 67111411 owe?', 'Has 67111411 paid the tuition?', 'Which students owe money?', 'What is the balance of 67111411?']:
        a = last_assistant(say(client, anan, q))
        assert a['body'].startswith('I cannot show fees or payments. Fees are handled by Finance and Student Services.'), q
        assert 'Handbook' not in a['body']
    a = last_assistant(say(client, anan, 'Show me the grades of student 67111422'))
    assert a['body'].startswith('I cannot look up the records of a single student.')
    a = last_assistant(say(client, anan, 'What is the weather today?'))  # it is not a question about classes
    assert 'weather' not in a['body'] and a['body'].startswith('I can show your classes')
    assert last_assistant(say(client, anan, 'What classes do I have today?'))['body'].startswith('Your classes today')
