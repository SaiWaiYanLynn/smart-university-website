"""Document requests: the kinds, the four states and the one place that changes them."""
from .common import audit
from .config import now
from .db import iso

# key -> (name, fee for each copy in THB)
DOCUMENTS = {'transcript': ('Official transcript', 100), 'certificate': ('Enrollment certificate', 0),
             'payment_letter': ('Tuition payment letter', 0), 'id_card': ('Student ID card replacement', 100)}
STATES = ('submitted', 'under_review', 'ready', 'collected')
STATUS_LABEL = {'submitted': 'Submitted', 'under_review': 'Under review', 'ready': 'Ready', 'collected': 'Collected'}
NEXT_ACTION = {'submitted': 'Start review', 'under_review': 'Mark ready', 'ready': 'Mark collected'}
NOTICE = {'under_review': ('Your request is under review', '{id} is under review at the Registrar.'),
          'ready': ('Your document is ready', '{id}, {type}, is ready. Collect it at the Registrar.'),
          'collected': ('Document collected', '{id}, {type}, was collected.')}


def title(key: str, copies: int) -> str:
    return DOCUMENTS[key][0] + (f', {copies} copies' if copies > 1 else '')


def fee_label(key: str, copies: int) -> str:
    total = DOCUMENTS[key][1] * copies
    return f'{total:,} THB, payable on collection' if total else 'No fee'


def create(con, user, key: str, copies: int) -> str:
    """Writes one new request. The caller holds the transaction."""
    last = max((int(r['id'].rsplit('-', 1)[1]) for r in con.execute('SELECT id FROM requests')), default=0)
    rid, at, name = f'REQ-2026-{last + 1:04d}', iso(now()), title(key, copies)
    con.execute('INSERT INTO requests VALUES (?,?,?,?,?,?,?,?,?)',
                (rid, user['id'], name, at, 'submitted', copies, 'Collect at the Registrar', fee_label(key, copies), 'Web assistant'))
    con.execute('INSERT INTO request_events (request_id, status, at) VALUES (?,?,?)', (rid, 'submitted', at))
    con.execute('INSERT INTO notifications (user_id, title, body, created_at) VALUES (?,?,?,?)', (user['id'], 'Request submitted', f'{rid}, {name}.', at))
    audit(con, user, 'request.create', rid, name)
    return rid


def advance(con, staff, request) -> str:
    """Moves a request to its next state and tells the student. The caller holds the transaction."""
    state = STATES[STATES.index(request['status']) + 1]
    at = iso(now())
    con.execute('UPDATE requests SET status = ? WHERE id = ?', (state, request['id']))
    con.execute('INSERT INTO request_events (request_id, status, at) VALUES (?,?,?)', (request['id'], state, at))
    head, body = NOTICE[state]
    con.execute('INSERT INTO notifications (user_id, title, body, created_at) VALUES (?,?,?,?)',
                (request['user_id'], head, body.format(id=request['id'], type=request['type']), at))
    audit(con, staff, 'request.state', request['id'], f'{STATUS_LABEL[request["status"]]} to {STATUS_LABEL[state]}')
    return state


def detail_json(con, r) -> dict:
    events = con.execute('SELECT status, at FROM request_events WHERE request_id = ? ORDER BY id', (r['id'],)).fetchall()
    reached = {e['status']: e['at'] for e in events}
    return {'id': r['id'], 'type': r['type'], 'status': r['status'], 'status_label': STATUS_LABEL[r['status']], 'copies': r['copies'],
            'delivery': r['delivery'], 'fee': r['fee'], 'channel': r['channel'], 'submitted_at': r['submitted_at'],
            'steps': [{'status': k, 'label': STATUS_LABEL[k], 'at': reached.get(k)} for k in STATES]}
