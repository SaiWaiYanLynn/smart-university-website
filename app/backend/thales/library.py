"""Library loans and the catalogue. The renewal rules are the ones of Student Handbook section 8.1, and they live only here."""
import re
from datetime import timedelta

from .common import audit, day_label, notify, parse
from .config import now
from .db import iso

MAX_RENEWALS = 2
LOAN_DAYS = 14

# (id, title, author, subject, copies, people who wait)
BOOKS = [
    (1, 'Clean Architecture', 'Robert C. Martin', 'software engineering', 3, 0),
    (2, 'Computer Networking: A Top-Down Approach', 'James Kurose and Keith Ross', 'computer networks', 2, 1),
    (3, 'Database System Concepts', 'Abraham Silberschatz, Henry Korth and S. Sudarshan', 'database systems', 4, 0),
    (4, 'Fundamentals of Database Systems', 'Ramez Elmasri and Shamkant Navathe', 'database systems', 2, 0),
    (5, 'Designing Data-Intensive Applications', 'Martin Kleppmann', 'database systems, distributed systems', 2, 0),
    (6, 'Introduction to Algorithms', 'Cormen, Leiserson, Rivest and Stein', 'algorithms', 5, 0),
    (7, 'Operating System Concepts', 'Abraham Silberschatz, Peter Galvin and Greg Gagne', 'operating systems', 3, 0),
    (8, 'Artificial Intelligence: A Modern Approach', 'Stuart Russell and Peter Norvig', 'artificial intelligence', 3, 0),
    (9, 'The Pragmatic Programmer', 'David Thomas and Andrew Hunt', 'programming', 2, 0),
    (10, 'Design Patterns', 'Gamma, Helm, Johnson and Vlissides', 'software engineering', 2, 0),
    (11, "Don't Make Me Think", 'Steve Krug', 'user experience, web design', 1, 0),
    (12, 'Computer Organization and Design', 'David Patterson and John Hennessy', 'computer organization', 2, 0),
    (13, 'Python Crash Course', 'Eric Matthes', 'programming, python', 4, 0),
    (14, 'Effective Java', 'Joshua Bloch', 'programming, java', 3, 0),
    (15, 'The C Programming Language', 'Brian Kernighan and Dennis Ritchie', 'programming', 2, 0),
    (16, 'Eloquent JavaScript', 'Marijn Haverbeke', 'web development, programming', 3, 0),
    (17, 'Learning Web Design', 'Jennifer Robbins', 'web design', 2, 0),
    (18, 'Security Engineering', 'Ross Anderson', 'information security', 2, 1),
    (19, 'Cryptography and Network Security', 'William Stallings', 'information security, cryptography', 3, 0),
    (20, 'Hands-On Statistical Learning', 'Gareth James, Daniela Witten, Trevor Hastie and Robert Tibshirani', 'data science, statistics', 3, 0),
    (21, 'Python for Data Analysis', 'Wes McKinney', 'data science, python', 3, 0),
    (22, 'Calculus: Early Transcendentals', 'James Stewart', 'mathematics, calculus', 6, 0),
    (23, 'Discrete Mathematics and Its Applications', 'Kenneth Rosen', 'mathematics', 4, 0),
    (24, 'Probability and Statistics for Engineers', 'Ronald Walpole', 'statistics, engineering', 3, 0),
    (25, 'Digital Design and Computer Organization', 'Morris Mano', 'digital logic', 2, 0),
    (26, 'Microelectronic Circuits', 'Adel Sedra and Kenneth Smith', 'electronics, engineering', 2, 0),
    (27, 'Engineering Mechanics: Statics', 'Russell Hibbeler', 'engineering', 3, 0),
    (28, 'Principles of Management', 'Stephen Robbins and Mary Coulter', 'business, management', 5, 0),
    (29, 'Marketing Management', 'Philip Kotler and Kevin Keller', 'business, marketing', 4, 0),
    (30, 'Financial Accounting', 'Jerry Weygandt', 'business, accounting', 4, 0),
    (31, 'Good Strategy Bad Strategy', 'Richard Rumelt', 'business, strategy', 2, 0),
    (32, 'Campbell Biology', 'Lisa Urry and Michael Cain', 'biology', 4, 0),
    (33, 'Molecular Biology of the Cell', 'Bruce Alberts', 'biology, biotechnology', 2, 0),
    (34, 'Organic Chemistry', 'Paula Bruice', 'chemistry', 3, 0),
    (35, 'Epidemiology: An Introduction', 'Kenneth Rothman', 'public health', 2, 0),
    (36, 'Public Health: What It Is and How It Works', 'Bernard Turnock', 'public health', 2, 0),
    (37, 'Academic Writing for Graduate Students', 'John Swales and Christine Feak', 'academic writing, english', 4, 0),
    (38, 'English for Information Technology', 'Maja Olejniczak', 'english, technical english', 3, 0),
    (39, 'The Mythical Man-Month', 'Frederick Brooks', 'software engineering, project management', 2, 0),
    (40, 'Refactoring', 'Martin Fowler', 'software engineering', 2, 0),
]
# (user, book, days from the demo date until the due date, renewals used)
LOANS = [('u_wyl', 1, 3, 0), ('u_wyl', 2, 14, 0), ('u_john', 3, 6, 2), ('u_min', 11, 8, 1), ('u_kan', 9, 10, 0), ('u_aye', 6, -3, 0), ('u_pyae', 10, 16, 0), ('u_nang', 13, 20, 0), ('u_myat', 7, 12, 1)]  # the last one is overdue, so that the Library staff have one to see


def refusal(loan) -> str | None:
    """Why this loan cannot be renewed, or None."""
    if loan['renewals'] >= MAX_RENEWALS:
        return 'You renewed this book two times, which is the limit.'
    if loan['waiting']:
        return 'Another person waits for this book.'
    return None


LOAN_SQL = """SELECT l.id, l.user_id, l.due_date, l.renewals, b.title, b.author, b.waiting FROM loans l JOIN books b ON b.id = l.book_id
              WHERE l.user_id = ? ORDER BY l.due_date, l.id"""


def loan_json(r) -> dict:
    due = parse(r['due_date'] + 'T00:00:00')
    return {'id': r['id'], 'title': r['title'], 'author': r['author'], 'due': f'{day_label(due)} {due.year}', 'due_short': day_label(due),
            'renewals_left': MAX_RENEWALS - r['renewals'], 'refusal': refusal(r)}


def loans_of(con, user_id: str) -> list[dict]:
    return [loan_json(r) for r in con.execute(LOAN_SQL, (user_id,)).fetchall()]


def search(con, query: str) -> list[dict]:
    """Books whose title, author or subject hold every word of the query. If no book holds all of them, books that hold
    any of the longer words. An empty query lists all books."""
    words = [w[:-1] if len(w) > 3 and w.endswith('s') else w for w in re.findall(r"[a-z0-9'+#-]+", query.lower())]
    rows = con.execute('SELECT b.*, b.copies - (SELECT COUNT(*) FROM loans l WHERE l.book_id = b.id) AS free FROM books b ORDER BY b.title').fetchall()
    text = {r['id']: f"{r['title']} {r['author']} {r['subject']}".lower() for r in rows}
    found = [r for r in rows if all(w in text[r['id']] for w in words)]
    if not found:
        longer = [w for w in words if len(w) > 3 and w not in ('about', 'book', 'with')]
        found = [r for r in rows if any(w in text[r['id']] for w in longer)]
    return [{'id': r['id'], 'title': r['title'], 'author': r['author'], 'subject': r['subject'], 'available': r['free'], 'copies': r['copies']} for r in found]


def renew(con, user, loan_id: int) -> tuple[bool, str]:
    """Renews one own loan and writes the audit record. The caller holds the transaction."""
    r = next((x for x in con.execute(LOAN_SQL, (user['id'],)).fetchall() if x['id'] == loan_id), None)
    if r is None:
        return False, 'That loan is not yours.'
    why = refusal(r)
    if why:
        audit(con, user, 'loan.refused', f'loan {loan_id}', f"{r['title']}: {why}")
        return False, why
    due = parse(r['due_date'] + 'T00:00:00') + timedelta(days=LOAN_DAYS)
    con.execute('UPDATE loans SET due_date = ?, renewals = renewals + 1 WHERE id = ?', (due.strftime('%Y-%m-%d'), loan_id))
    audit(con, user, 'loan.renew', f'loan {loan_id}', f"{r['title']}, new due date {due.strftime('%Y-%m-%d')}")
    notify(con, user['id'], 'Loan renewed', f"{r['title']} is now due on {day_label(due)}.", '/library')
    return True, f"{r['title']} is now due on {day_label(due)} {due.year}."


def staff_loans(con, soon: int = 7) -> list[dict]:
    """Every loan with its state for the Library staff: overdue, due soon, or on loan. The oldest due date comes first."""
    today = now().date()
    rows = con.execute('SELECT l.id, l.due_date, l.renewals, b.title, u.name, u.student_no FROM loans l JOIN books b ON b.id = l.book_id '
                       'JOIN users u ON u.id = l.user_id ORDER BY l.due_date, u.name').fetchall()
    out = []
    for r in rows:
        due = parse(r['due_date'] + 'T00:00:00')
        left = (due.date() - today).days
        out.append({'id': r['id'], 'title': r['title'], 'student': r['name'], 'student_no': r['student_no'], 'due': f'{day_label(due)} {due.year}', 'due_short': day_label(due),
                    'days_left': left, 'state': 'overdue' if left < 0 else 'due soon' if left <= soon else 'on loan', 'renewals': r['renewals']})
    return out
