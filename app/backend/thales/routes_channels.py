"""The webhook of Chatwoot, and the link between a chat account and a student account."""
import secrets

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request

from . import auth, channels, chatwoot
from .config import settings
from .db import db, tx

router = APIRouter(prefix='/api', tags=['channels'])


@router.post('/channels/chatwoot')
async def chatwoot_webhook(request: Request, background: BackgroundTasks, token: str = ''):
    """Chatwoot calls this for every event. It answers at once and works on in the background, because the model can take seconds."""
    if not settings.chatwoot_webhook_token or not secrets.compare_digest(token, settings.chatwoot_webhook_token):
        raise HTTPException(403, 'This call is not allowed.')
    try:
        payload = await request.json()
    except ValueError:
        raise HTTPException(400, 'The body is not JSON.')
    background.add_task(safe_handle, payload)
    return {'ok': True}


async def safe_handle(payload: dict) -> None:
    try:
        await channels.handle(payload)
    except Exception:  # one bad event must never stop the next one
        channels.log.exception('A channel event failed')


@router.post('/link-code')
def link_code(user=Depends(auth.current_user)):
    with db() as con:
        with tx(con):
            code = channels.new_code(con, user['id'])
    return {'code': code, 'minutes': channels.CODE_MINUTES, 'ready': chatwoot.configured(),
            'line': settings.line_account, 'telegram': settings.telegram_bot}


@router.get('/links')
def links(user=Depends(auth.current_user)):
    with db() as con:
        rows = con.execute('SELECT id, channel, linked_at FROM channel_links WHERE user_id = ? ORDER BY id', (user['id'],)).fetchall()
    return {'items': [{'id': r['id'], 'channel': channels.LABEL[r['channel']], 'linked_at': r['linked_at']} for r in rows],
            'ready': chatwoot.configured(), 'line': settings.line_account, 'telegram': settings.telegram_bot}


@router.delete('/links/{link_id}')
def unlink(link_id: int, user=Depends(auth.current_user)):
    with db() as con:
        done = con.execute('DELETE FROM channel_links WHERE id = ? AND user_id = ?', (link_id, user['id'])).rowcount
    if not done:
        raise HTTPException(404, 'This link does not exist, or it is not yours.')
    return {'ok': True}
