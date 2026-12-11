"""Library loans and the catalogue. The renewal rules are the ones of Student Handbook section 8.1, and they live only here."""
import re
from datetime import timedelta

from .common import audit, day_label, parse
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
]
# (user, book, days from the demo date until the due date, renewals used)
LOANS = [('u_wyl', 1, 3, 0), ('u_wyl', 2, 14, 0), ('u_john', 3, 6, 2), ('u_min', 11, 8, 1), ('u_kan', 9, 10, 0)]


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
    return [{'id': r['id'], 'title': r['title'], 'author': r['author'], 'available': r['free'], 'copies': r['copies']} for r in found]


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
    con.execute('INSERT INTO notifications (user_id, title, body, created_at) VALUES (?,?,?,?)',
                (user['id'], 'Loan renewed', f"{r['title']} is now due on {day_label(due)}.", iso(now())))
    return True, f"{r['title']} is now due on {day_label(due)} {due.year}."
