"""The Student Handbook of the fictional Thales University, and a simple search over it.

The assistant answers a rule question only with the words of a section, and names the section. The search matches keywords.
The full design uses vector search over real documents. The prototype does not.
"""
import re

TITLE = 'Student Handbook 2026'

# (number, chapter, title, text, keywords)
_ROWS = [
    ('2.1', 'Study and attendance', 'Attendance', 'You must attend at least 80 percent of the classes of a course. If you attend less, you cannot take the final exam of that course.',
     'attendance, attend, absent, absence, miss class, missed class, skip class, miss too many classes, miss many classes, missing classes, how many classes can i miss'),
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
    ('2.3', 'Study and attendance', 'Leave of absence', 'You can take a leave of absence of one or two semesters for illness, family reasons or work. Apply to the Registrar before the semester starts. The leave does not count toward the maximum study time of 8 years.',
     'leave of absence, take a leave, pause my studies, suspend my studies, take a break from studies'),
    ('3.3', 'Exams and grades', 'Exam rules', 'Arrive 15 minutes before the exam and bring your student ID card. You cannot enter after the first 30 minutes. Phones and smart watches stay in your bag. A student who copies fails the course.',
     'exam rules, exam day, bring to the exam, late to an exam, enter the exam room, cheating, copy in the exam'),
    ('3.4', 'Exams and grades', 'Grading scale', 'The grades are A (4.0), B+ (3.5), B (3.0), C+ (2.5), C (2.0), D+ (1.5), D (1.0) and F (0). A grade of D is the lowest pass. A retake replaces the earlier grade in the grade point average.',
     'grading scale, grade points, what is a pass, passing grade, how is gpa calculated, gpa scale, retake a course'),
    ('3.5', 'Exams and grades', 'Graduation requirements', 'A student of the BSc Information and Communication Technology needs 132 credits and a grade point average of at least 2.00. Apply to graduate in the last semester through the Registrar.',
     'graduation, graduate, graduation requirements, credits to graduate, apply to graduate'),
    ('4.3', 'Fees and payment', 'Scholarships', 'The University gives merit awards for a grade point average of 3.50 or higher, and need-based awards for students in financial difficulty. An award covers 25, 50 or 100 percent of tuition. To keep it you must pass all courses and stay above 3.00. Applications for Semester 2/2026 close on 8 January 2027.',
     'scholarship, scholarships, merit award, need-based, financial aid, financial help, tuition discount'),
    ('4.4', 'Fees and payment', 'Refunds', 'If you withdraw from the University in the first two weeks of a semester, you get 80 percent of the tuition back. After the second week there is no refund. Ask the Registrar for the form.',
     'refund, get my money back, tuition refund, withdraw from the university, drop out, get a refund, refund if i withdraw, money back, get my money back'),
    ('9.1', 'Student support', 'Counselling', 'Student Services offers free and private counselling on study, health and personal problems, on weekdays from 09:00 to 16:00. Ask the assistant to book an appointment with an advisor.',
     'counselling, counseling, counsellor, stress, mental health, talk to someone, advisor appointment'),
    ('9.2', 'Student support', 'IT services and passwords', 'Your student account gives you Wi-Fi, the portal and the email. If you forget your password, ask the IT Help Desk in Building 1, room 105, and show your student ID card. The desk opens on weekdays from 08:30 to 16:30.',
     'forgot my password, reset my password, password reset, wifi, wi-fi, it help desk, student email, cannot log in'),
    ('10.1', 'Campus', 'Opening hours', 'The Library opens from 08:00 to 20:00, and until 22:00 from 14 December 2026 to the end of the exam period. The Learning Commons opens every day from 08:00 to 20:00. The cafeteria opens from 07:00 to 19:00. The sports centre opens from 06:00 to 21:00.',
     'opening hours, opening time, opening times, when does the library open, what time does the library open, library open, open until, what time does the library close, closing time, library hours, cafeteria hours, gym hours, sports centre'),
]
_ROWS.sort(key=lambda r: tuple(int(x) for x in r[0].split('.')))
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
