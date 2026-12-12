"""Talks to Chatwoot. Chatwoot owns the LINE and Telegram accounts. Our backend answers through its API with plain text.

Tests set TRANSPORT to an httpx.MockTransport, so no test calls a real server.
"""
import logging

import httpx

from .config import settings

log = logging.getLogger('thales.chatwoot')
TRANSPORT: httpx.BaseTransport | None = None


def configured() -> bool:
    return bool(settings.chatwoot_url and settings.chatwoot_account_id and settings.chatwoot_bot_token)


def _target(conversation_id: int) -> tuple[str, dict, dict]:
    url = f'{settings.chatwoot_url.rstrip("/")}/api/v1/accounts/{settings.chatwoot_account_id}/conversations/{conversation_id}/messages'
    return url, {'api_access_token': settings.chatwoot_bot_token}, {'message_type': 'outgoing', 'private': False}


async def send(conversation_id: int, text: str) -> bool:
    """Sends one plain text message into a Chatwoot conversation. A failure is logged and returns False."""
    if not configured():
        return False
    url, headers, body = _target(conversation_id)
    try:
        async with httpx.AsyncClient(transport=TRANSPORT, timeout=15) as client:
            res = await client.post(url, headers=headers, json=body | {'content': text})
        res.raise_for_status()
        return True
    except httpx.HTTPError as e:
        log.warning('Chatwoot did not accept a message for conversation %s: %s', conversation_id, e.__class__.__name__)
        return False


def send_sync(conversation_id: int, text: str) -> bool:
    """The same for code that is not async, such as the reply of a staff member."""
    if not configured():
        return False
    url, headers, body = _target(conversation_id)
    try:
        with httpx.Client(transport=TRANSPORT, timeout=15) as client:
            res = client.post(url, headers=headers, json=body | {'content': text})
        res.raise_for_status()
        return True
    except httpx.HTTPError as e:
        log.warning('Chatwoot did not accept a message for conversation %s: %s', conversation_id, e.__class__.__name__)
        return False


async def download(url: str) -> bytes | None:
    """Fetches a photo that a user sent. Chatwoot gives a signed address for it."""
    try:
        async with httpx.AsyncClient(transport=TRANSPORT, timeout=20, follow_redirects=True) as client:
            res = await client.get(url)
        res.raise_for_status()
        return res.content
    except httpx.HTTPError as e:
        log.warning('A photo could not be downloaded: %s', e.__class__.__name__)
        return None
