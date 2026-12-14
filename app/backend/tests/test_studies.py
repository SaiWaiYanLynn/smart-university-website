"""Timetable, grades and the library, on the pages and in the chat."""
import pytest

from thales.config import settings

from .conftest import sign_in
from .test_journeys import last_assistant, say


@pytest.fixture(autouse=True)
def scripted():
    settings.assistant_mode = 'scripted'
    settings.openrouter_api_key = ''
    yield


def test_grades_are_computed_and_a_retake_replaces_the_fail(client):
    s = client.get('/api/studies', headers=sign_in(client)).json()
    assert s['gpa'] == 3.43 and s['credits'] == 66
    assert [x['gpa'] for x in s['semesters']] == [3.5, 3.25, 2.92, 3.5]
    assert s['next']['code'] == 'ICT440' and s['next']['when'] == 'Today'


def test_dashboard_cards_come_from_the_records(client):
    d = client.get('/api/dashboard', headers=sign_in(client)).json()
    assert d['next_class'] == {'title': 'Today 13:00', 'note': 'ICT440 Project Studio, Studio 2'}
    assert d['gpa']['title'] == '3.43' and d['loans'] == {'title': '2 books', 'note': 'Next due on 18 December'}


def test_a_student_with_no_records_sees_empty_values(client):
    h = sign_in(client, '67111447')
    d = client.get('/api/dashboard', headers=h).json()
    assert d['next_class']['title'] == 'None' and d['gpa']['title'] == 'None'
    assert client.get('/api/studies', headers=h).json()['semesters'] == []


def test_renewal_follows_the_rules(client):
    h = sign_in(client)
    loans = client.get('/api/library', headers=h).json()['loans']
    clean, networks = loans
    url = '/api/library/loans/{}/renew'
    assert 'waits' in client.post(url.format(networks['id']), headers=h).json()['detail']
    for due in ('1 January', '15 January'):
        assert due in client.post(url.format(clean['id']), headers=h).json()['message']
    assert client.post(url.format(clean['id']), headers=h).status_code == 409  # two renewals are the limit
    assert client.post(url.format(clean['id']), headers=sign_in(client, '67111422')).status_code == 404


def test_renewal_in_chat_needs_a_yes(client):
    h = sign_in(client)
    a = last_assistant(say(client, h, 'Please renew Clean Architecture'))
    assert a['pending'] and '18 December' in a['body']
    assert client.get('/api/library', headers=h).json()['loans'][0]['due_short'] == '18 December'
    assert 'now due on 1 January 2027' in last_assistant(say(client, h, 'yes, renew it'))['body']
    assert 'Another person waits' in last_assistant(say(client, h, 'renew computer networking'))['body']


def test_renew_without_a_title_asks_which_book(client):
    a = last_assistant(say(client, sign_in(client), 'renew my book'))
    assert 'Which book' in a['body'] and not a['pending']


@pytest.mark.parametrize('question, expected', [
    ('What class do I have next?', 'ICT440 Project Studio, today at 13:00'),
    ('Show my timetable', 'Thursday 09:00 to 12:00: ICT430'),
    ('What is my GPA?', 'average is 3.43'),
    ('What books do I have?', 'Clean Architecture, due 18 December'),
    ('Do you have books about database systems?', 'Database System Concepts'),
    ('How many times can I renew a book?', 'section 8.1'),
    ('Can I appeal a grade?', 'section 3.2'),
    ('I need a room on Thursday afternoon', 'How many people?'),
])
def test_questions_reach_the_right_tool(client, question, expected):
    assert expected in last_assistant(say(client, sign_in(client), question))['body']


def test_the_catalogue_search_counts_free_copies(client):
    books = client.get('/api/library?q=architecture', headers=sign_in(client)).json()['books']
    assert books == [{'id': 1, 'title': 'Clean Architecture', 'author': 'Robert C. Martin', 'subject': 'software engineering', 'available': 2, 'copies': 3}]


def test_a_long_search_still_finds_the_book(client):
    h = sign_in(client)
    books = client.get('/api/library?q=machine intelligence artificial intelligence', headers=h).json()['books']
    assert [b['title'] for b in books] == ['Artificial Intelligence: A Modern Approach']
    assert client.get('/api/library?q=gardening', headers=h).json()['books'] == []
