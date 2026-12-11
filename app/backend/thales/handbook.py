"""The Student Handbook of the fictional Thales University, and a simple search over it.

The assistant answers a rule question only with the words of a section, and names the section. The search matches keywords.
The full design uses vector search over real documents. The prototype does not.
"""
import re

TITLE = 'Student Handbook 2026'

# (number, chapter, title, text, keywords)
_ROWS = [
    ('2.1', 'Study and attendance', 'Attendance', 'You must attend at least 80 percent of the classes of a course. If you attend less, you cannot take the final exam of that course.',
     'attendance, attend, absent, absence, miss class, missed class, skip class'),
    ('2.2', 'Study and attendance', 'Adding and dropping courses', 'You can add or drop a course in the first two weeks of a semester. After that you can withdraw until week 10, and the course shows a W on the transcript.',
     'add a course, drop a course, add course, drop course, add or drop, withdraw, withdrawal'),
    ('3.1', 'Exams and grades', 'Missed exams', 'If you miss an exam because of illness or an emergency, submit a make-up request with a document within 3 working days.',
     'miss exam, missed exam, miss an exam, miss my exam, make-up exam, makeup exam, sick exam'),
    ('3.2', 'Exams and grades', 'Grade appeals', 'You can appeal a grade within 14 days after the grade is published. Write to the Registrar and give your reason.',
     'appeal, grade appeal, wrong grade, check my grade'),
    ('4.1', 'Fees and payment', 'Payment deadline and method', 'Tuition for Semester 1/2026 is due on 18 December 2026. Pay by bank transfer to the University account, then send the slip in the chat. A staff member checks every slip.',
     'deadline, due date, how to pay, pay tuition, pay my tuition, payment method, bank transfer, slip, pay the fee'),
    ('4.2', 'Fees and payment', 'Late payment', 'A late payment has a fee of 500 THB. Course registration for the next semester stays closed until the balance is 0 THB.',
     'late payment, pay late, late fee, penalty, not paid in time'),
    ('5.1', 'Study rooms', 'Booking a room', 'Study rooms are booked in slots of two hours, for 1 to 12 people. You can hold one room at a time slot. Book through the assistant or on the booking page.',
     'book a room, room booking, study room, how long can i book, how many people'),
    ('5.2', 'Study rooms', 'Cancelling a booking', 'You can cancel a booking up to 2 hours before the start time. After that the booking stays and the room is held for your group.',
     'cancel, cancellation, cancel a booking, cancel my booking'),
    ('6.1', 'Documents', 'Requesting a document', 'You can request an official transcript, an enrollment certificate, a tuition payment letter or a new student ID card. Ask the assistant, and follow the state in My requests.',
     'request a document, request a transcript, get a transcript, which documents can, request a certificate'),
    ('6.2', 'Documents', 'Document fees and time', 'An official transcript costs 100 THB for each copy. A new student ID card costs 100 THB. An enrollment certificate and a tuition payment letter are free. Documents are ready in 3 working days. Collect them at the Registrar.',
     'cost, price, how much is a transcript, how much is, how long, when ready, collect, lost id card, lost card, replacement card'),
    ('7.3', 'International students', 'Student visa renewal', 'You need three documents: an enrollment certificate, an official transcript and a tuition payment letter. Request them at least 30 days before your visa ends.',
     'visa, visa renewal, renew my visa, immigration'),
    ('8.1', 'Library', 'Loans and renewals', 'You can borrow up to 5 books for 14 days. You can renew a loan two times if no other person waits for the book. A late book costs 5 THB a day.',
     'library, borrow, loan, renew a book, overdue book, late book'),
]
SECTIONS = [{'number': n, 'chapter': c, 'title': t, 'text': x, 'keywords': [k.strip() for k in kw.split(',')]} for n, c, t, x, kw in _ROWS]


def search(query: str) -> dict | None:
    """The section whose keywords match the query best, or None. A longer keyword counts more."""
    q = ' ' + re.sub(r'[^a-z0-9-]+', ' ', query.lower()) + ' '
    best, score = None, 0
    for s in SECTIONS:
        n = sum(len(k.split()) ** 2 for k in s['keywords'] if re.search(rf' {re.escape(k)}s? ', q))
        if n > score:
            best, score = s, n
    return best
