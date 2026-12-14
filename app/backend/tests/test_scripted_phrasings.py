"""Everyday phrasings that the scripted brain must answer correctly, one for each role. Found by an audit on 14 December 2026."""
import pytest
from .conftest import sign_in
from .test_journeys import say, last_assistant

# (user, message, text that must be in the reply)
CASES = [
 ('67111411', 'How much do I owe?', '12,500 THB'), ('67111411', 'what is my balance', '12,500 THB'), ('67111411', 'Do I have any unpaid fees?', '12,500 THB'),
 ('67111411', 'When is my next class?', 'ICT440'), ('67111411', 'show my timetable', 'Monday 13:00'), ('67111411', 'What are my grades?', '3.43'), ('67111411', 'What is my GPA?', '3.43'),
 ('67111411', 'Which books do I have on loan?', 'Clean Architecture'), ('67111411', 'Show my bookings', 'Learning Commons C2'), ('67111411', 'What is the status of my transcript request?', 'REQ-2026-0481'),
 ('67111411', 'Show my requests', 'REQ-2026-0455'), ('67111411', 'How many credits do I have?', '66 of 132'),
 ('67111411', 'What is the library opening time?', '08:00 to 20:00'), ('67111411', 'What is the refund rule?', 'Source: Student Handbook 2026, section 4.4'),
 ('67111411', 'Can I get a refund if I withdraw?', 'section 4.4'), ('67111411', 'How do I reset my password?', 'IT Help Desk'), ('67111411', 'What is the late fee?', '500 THB'),
 ('67111411', 'What is the visa renewal process?', 'section 7.3'), ('67111411', 'How do I add or drop a course?', 'section 2.2'), ('67111411', 'What is the graduation requirement?', '132 credits'),
 ('67111411', 'Can I take a leave of absence?', 'section 2.3'), ('67111411', 'Search the library for networks', 'Computer Networking'), ('67111411', 'I need an enrollment certificate', 'Enrollment certificate'),
 ('67111411', 'Cancel my booking', 'cancel'), ('67111411', 'Book a room for 4 people on Friday morning', 'Friday 18 December'),
 ('sarah.k', 'Who has not paid the tuition?', '4 students have not paid'), ('sarah.k', 'Show me the requests that wait', 'document requests wait'), ('sarah.k', 'How many requests are open?', 'document requests wait'),
 ('sarah.k', 'What is the late payment fee?', '500 THB'), ('sarah.k', 'Remind the students about fees', 'Draft for'),
 ('david.t', 'List unpaid students', '4 students have not paid'), ('lucy.l', 'Which books are overdue?', 'overdue'), ('lucy.l', 'What is the library opening time?', '08:00 to 20:00'),
 ('emma.p', 'Which documents are waiting?', 'document requests wait'),
 ('dr.adams', 'Who missed the most classes?', 'ICT440'), ('dr.adams', 'Which of my students are at risk?', 'ICT440'), ('dr.adams', 'Who are my advisees?', 'You advise 3 students'),
 ('dr.adams', 'What do I teach today?', 'ICT440'), ('dr.adams', 'Show attendance of ICT440', 'ICT440'), ('dr.adams', 'When is my next class?', 'ICT440'),
 ('dr.adams', 'What is the attendance rule?', 'section 2.1'), ('dr.stone', 'Who is below 80 percent?', 'ICT402'), ('dr.stone', 'When is my next class?', 'ICT402'),
]

@pytest.mark.parametrize('user,q,expect', CASES)
def test_case(client, user, q, expect):
    a = last_assistant(say(client, sign_in(client, user), q))
    assert expect.lower() in a['body'].lower(), a['body']
