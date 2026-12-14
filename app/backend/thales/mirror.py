"""One history for every chat. A message in one channel is shown in the other chat apps that the user linked.

The web chat keeps the whole history in the portal. LINE and Telegram show what the user did in the other places, so a person who switches
from the web to LINE meets the same conversation. Chatwoot sends every message of ours as an outgoing message, and our webhook ignores those, so nothing loops.
"""
from . import chatwoot
from .db import db

LABEL = {'web': 'the web', 'line': 'LINE', 'telegram': 'Telegram'}


def targets(con, user_id: str, origin: str | None = None) -> list[int]:
    """The Chatwoot conversations of the chat apps that the user linked, without the channel where the message came from."""
    rows = con.execute('SELECT channel, chatwoot_conversation_id FROM channel_links WHERE user_id = ? AND chatwoot_conversation_id IS NOT NULL', (user_id,)).fetchall()
    return [r['chatwoot_conversation_id'] for r in rows if r['channel'] != origin]


def lines(origin: str, text: str, replies: list[str], photo: bool = False) -> list[str]:
    """What the other chats see: the words of the user, then the answers."""
    who = f'You, on {LABEL.get(origin, origin)}: '
    first = [who + text] if text else [who + 'a photo of a payment slip'] if photo else []
    return first + list(replies)


def send_all(user_id: str, origin: str, texts: list[str]) -> None:
    """For code that is not async. The web chat calls it in a background task, so the user does not wait for Chatwoot."""
    if not texts:
        return
    with db() as con:
        ids = targets(con, user_id, origin)
    for cid in ids:
        for text in texts:
            chatwoot.send_sync(cid, text)


async def send_all_async(user_id: str, origin: str, texts: list[str]) -> None:
    if not texts:
        return
    with db() as con:
        ids = targets(con, user_id, origin)
    for cid in ids:
        for text in texts:
            await chatwoot.send(cid, text)
