"""The staff console: waiting chats, takeover, reply, release, queue and audit log."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from . import auth, channels, documents, engine, library, rights, tools
from .common import audit, day_label, parse
from .config import now
from .db import db, iso, tx

router = APIRouter(prefix='/api/staff', tags=['staff'])
staff = auth.require_role('staff')


def need(*needed: str):
    """A staff route that only the units with these rights may use. The unit of the account decides, never the message or the address."""
    def dep(user=Depends(staff)):
        have = rights.rights_of(user)
        for r in needed:
            if r not in have:
                raise HTTPException(403, f"This is not part of the work of {user['unit']}. Ask {rights.OWNER[r]}.")
        return user
    return dep


chats, requests_, payments, loans = need('chats'), need('requests'), need('payments'), need('library')

REASONS = {'payment_slip': 'Payment slip sent for checking'}


def ago(at: str) -> str:
    minutes = int((now() - parse(at)).total_seconds() // 60)
    if minutes < 1:
        return 'just now'
    if minutes < 60:
        return f'{minutes} min ago'
    hours = minutes // 60
    return f'{hours} h ago' if hours < 24 else f'{hours // 24} days ago'


def row_json(con, c) -> dict:
    student = con.execute('SELECT name, student_no, initials FROM users WHERE id = ?', (c['user_id'],)).fetchone()
    last = con.execute("SELECT body, sender FROM messages WHERE conversation_id = ? AND sender != 'system' ORDER BY id DESC LIMIT 1", (c['id'],)).fetchone()
    return {'id': c['id'], 'student': student['name'], 'student_no': student['student_no'], 'initials': student['initials'], 'owner': c['owner'],
            'reason': REASONS.get(c['reason'] or '', c['reason']), 'handed_at': c['handed_at'], 'ago': ago(c['handed_at'] or c['created_at']),
            'preview': (last['body'][:90] if last else ''), 'channel': channels.channel_of(con, c['id'])}


@router.get('/conversations')
def conversations(user=Depends(chats)):
    with db() as con:
        rows = con.execute("SELECT * FROM conversations WHERE kind = 'student_chat' AND owner != 'assistant' ORDER BY handed_at DESC").fetchall()
        return {'items': [row_json(con, c) for c in rows]}


def fees_of(con, user_id: str) -> dict:
    """What staff need beside a slip: the open charge, or else the last payment."""
    ch = con.execute("SELECT * FROM charges WHERE user_id = ? AND status = 'open' ORDER BY due_date", (user_id,)).fetchone()
    last = con.execute('SELECT p.amount, p.recorded_at FROM payments p JOIN charges c ON c.id = p.charge_id WHERE c.user_id = ? ORDER BY p.recorded_at DESC', (user_id,)).fetchone()
    return {'open': {'charge_id': ch['id'], 'description': ch['description'], 'amount': ch['amount'],
                     'due': day_label(parse(ch['due_date'] + 'T00:00:00'))} if ch else None,
            'last_paid': {'amount': last['amount'], 'on': day_label(parse(last['recorded_at']))} if last else None}


def load(con, conv_id: int):
    c = con.execute("SELECT * FROM conversations WHERE id = ? AND kind = 'student_chat'", (conv_id,)).fetchone()
    if c is None:
        raise HTTPException(404, 'This conversation does not exist.')
    return c


@router.get('/conversations/{conv_id}')
def conversation(conv_id: int, user=Depends(chats), after: int = 0):
    with db() as con:
        c = load(con, conv_id)
        if c['owner'] == 'assistant':  # a chat that nobody passed to Student Services stays private
            raise HTTPException(404, 'This conversation is not with Student Services.')
        st = con.execute('SELECT name, student_no, program, year, initials FROM users WHERE id = ?', (c['user_id'],)).fetchone()
        owner = con.execute('SELECT name FROM users WHERE id = ?', (c['staff_id'],)).fetchone() if c['staff_id'] else None
        return {'id': c['id'], 'owner': c['owner'], 'owner_name': owner['name'] if owner else None, 'mine': c['staff_id'] == user['id'],
                'student': dict(st), 'channel': channels.channel_of(con, c['id']), 'reason': REASONS.get(c['reason'] or '', c['reason']), 'handed_at': c['handed_at'],
                'messages': engine.thread(con, c['id'], after), 'fees': fees_of(con, c['user_id'])}


@router.post('/conversations/{conv_id}/take')
def take(conv_id: int, user=Depends(chats)):
    with db() as con:
        with tx(con):
            c = load(con, conv_id)
            if c['owner'] == 'assistant':
                raise HTTPException(409, 'The assistant is handling this conversation.')
            if c['owner'] == 'staff' and c['staff_id'] != user['id']:
                raise HTTPException(409, 'Another staff member is handling this conversation.')
            con.execute("UPDATE conversations SET owner = 'staff', staff_id = ? WHERE id = ?", (user['id'], conv_id))
            audit(con, user, 'conversation.take', f'conversation {conv_id}', 'Staff took over the chat')
    return {'ok': True}


class ReplyIn(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


@router.post('/conversations/{conv_id}/reply')
def reply(conv_id: int, body: ReplyIn, user=Depends(chats)):
    with db() as con:
        c = load(con, conv_id)
        if c['owner'] != 'staff' or c['staff_id'] != user['id']:
            raise HTTPException(409, 'Take over the conversation before you reply.')
        engine.add_message(con, conv_id, 'staff', f"{user['name']}, {user['unit']}", body.text.strip())
        channels.relay_staff(con, c['user_id'], conv_id, body.text.strip())
        return {'messages': engine.thread(con, conv_id)[-1:]}


@router.post('/conversations/{conv_id}/release')
def release(conv_id: int, user=Depends(chats)):
    with db() as con:
        with tx(con):
            c = load(con, conv_id)
            if c['owner'] != 'staff' or c['staff_id'] != user['id']:
                raise HTTPException(409, 'You are not handling this conversation.')
            con.execute("UPDATE conversations SET owner = 'assistant', staff_id = NULL, reason = NULL, handed_at = NULL WHERE id = ?", (conv_id,))
            engine.add_message(con, conv_id, 'system', None, 'Student Services released the conversation. The assistant is back.')
            audit(con, user, 'conversation.release', f'conversation {conv_id}', 'Staff released the chat to the assistant')
    return {'ok': True}


class PaymentIn(BaseModel):
    charge_id: int  # the charge that the staff member saw


@router.post('/conversations/{conv_id}/payment')
def record_payment(conv_id: int, body: PaymentIn, user=Depends(need('chats', 'payments'))):
    """The button beside the slip. It writes the same record as the assistant does after a yes."""
    with db() as con:
        c = load(con, conv_id)
        if c['owner'] != 'staff' or c['staff_id'] != user['id']:
            raise HTTPException(409, 'Take over the conversation before you record a payment.')
        if con.execute('SELECT 1 FROM charges WHERE id = ? AND user_id = ?', (body.charge_id, c['user_id'])).fetchone() is None:
            raise HTTPException(404, 'That charge does not belong to this student.')
        outcome = tools.apply_record_payment(con, user, {'charge_id': body.charge_id})
        if (outcome.data or {}).get('refused'):
            raise HTTPException(409, 'A payment record already exists for this charge. Nothing was changed.')
        return {'fees': fees_of(con, c['user_id'])}


@router.get('/queue')
def queue(user=Depends(staff)):
    """The chats and the requests of the rights of the unit. A unit with neither gets an empty list."""
    have = rights.rights_of(user)
    with db() as con:
        chats_ = con.execute("SELECT * FROM conversations WHERE kind = 'student_chat' AND owner != 'assistant' ORDER BY handed_at").fetchall() if 'chats' in have else []
        reqs = con.execute("SELECT r.*, u.name FROM requests r JOIN users u ON u.id = r.user_id WHERE r.status != 'collected' ORDER BY r.submitted_at").fetchall() if 'requests' in have else []
        items = [{'kind': 'chat', 'id': c['id'], 'title': f"{REASONS.get(c['reason'] or '', 'Chat')}: {con.execute('SELECT name FROM users WHERE id = ?', (c['user_id'],)).fetchone()['name']}",
                  'state': 'Waiting for staff' if c['owner'] == 'waiting' else 'Staff handling', 'ago': ago(c['handed_at'] or c['created_at']), 'at': c['handed_at'] or c['created_at']} for c in chats_]
        items += [{'kind': 'request', 'id': r['id'], 'title': f"{r['id']}, {r['type']}: {r['name']}", 'state': documents.STATUS_LABEL[r['status']],
                   'ago': ago(r['submitted_at']), 'at': r['submitted_at']} for r in reqs]
        items.sort(key=lambda i: i['at'])
        return {'items': items, 'waiting_chats': sum(1 for c in chats_ if c['owner'] == 'waiting')}


@router.get('/fees')
def unpaid_fees(user=Depends(payments)):
    """The students with an open charge, for Finance and Student Services."""
    with db() as con:
        rows = tools.unpaid(con)
    today = now().date()
    return {'items': [{'name': r['name'], 'student_no': r['student_no'], 'amount': r['amount'], 'description': r['description'],
                       'due': day_label(parse(r['due_date'] + 'T00:00:00')), 'days_left': (parse(r['due_date'] + 'T00:00:00').date() - today).days} for r in rows],
            'total': sum(r['amount'] for r in rows)}


@router.get('/loans')
def library_loans(user=Depends(loans)):
    """The library loans with their state, for the Library."""
    with db() as con:
        return {'items': library.staff_loans(con)}


def load_request(con, request_id: str):
    r = con.execute('SELECT r.*, u.name, u.student_no FROM requests r JOIN users u ON u.id = r.user_id WHERE r.id = ?', (request_id,)).fetchone()
    if r is None:
        raise HTTPException(404, 'This request does not exist.')
    return r


def staff_request_json(con, r) -> dict:
    return documents.detail_json(con, r) | {'student': r['name'], 'student_no': r['student_no'], 'next_action': documents.NEXT_ACTION.get(r['status'])}


@router.get('/requests/{request_id}')
def request_detail(request_id: str, user=Depends(requests_)):
    with db() as con:
        return staff_request_json(con, load_request(con, request_id))


class AdvanceIn(BaseModel):
    expected: str  # the state that the staff member saw


@router.post('/requests/{request_id}/advance')
def advance_request(request_id: str, body: AdvanceIn, user=Depends(requests_)):
    with db() as con:
        with tx(con):
            r = load_request(con, request_id)
            if r['status'] != body.expected or r['status'] == 'collected':
                raise HTTPException(409, 'The request changed in the meantime. Look at it again.')
            documents.advance(con, user, r)
        return staff_request_json(con, load_request(con, request_id))


@router.get('/audit')
def audit_log(user=Depends(staff), limit: int = 100):
    """Student Services reads every record. Another unit reads the records of its own rights."""
    prefixes = rights.audit_prefixes(user)
    where, args = '', []
    if prefixes is not None:
        if not prefixes:
            return {'items': [], 'scope': 'Your unit has no audit records.'}
        where = 'WHERE ' + ' OR '.join('action LIKE ?' for _ in prefixes)
        args = [p + '%' for p in prefixes]
    with db() as con:
        rows = con.execute(f'SELECT * FROM audit {where} ORDER BY id DESC LIMIT ?', (*args, min(limit, 300))).fetchall()
    return {'scope': 'All records' if prefixes is None else f"Records of the work of {user['unit']}",
            'items': [{'id': r['id'], 'at': r['at'], 'time': parse(r['at']).strftime('%d %b, %H:%M'), 'actor': r['actor_name'], 'action': r['action'], 'target': r['target'], 'detail': r['detail']} for r in rows]}
