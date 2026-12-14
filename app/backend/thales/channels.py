"""LINE and Telegram, through Chatwoot.

Chatwoot receives the message and calls our webhook. The assistant of the web chat answers it, so all channels share one conversation history.
A person links a chat account to a student account with a one-time code from the portal. The assistant never trusts a name from the message.
Every reply is plain text.
"""
import logging
import re
import secrets
import time

from . import chatwoot, engine, mirror
from .config import now
from .db import db, iso
from .routes_chat import kind_of, sniff_image, store_image

log = logging.getLogger('thales.channels')
CHANNELS = {'Channel::Line': 'line', 'Channel::Telegram': 'telegram'}
LABEL = {'web': 'Web chat', 'line': 'LINE', 'telegram': 'Telegram'}
CODE_MINUTES = 10

INTRO = ('Hello, I am the Thales University assistant. To use me here, link this chat to your account. '
         'Sign in to the student portal, open Profile, choose Get a code, and send me the message: link 123456 (with your own code).')
LINKED = 'Linked. {name}, you can now ask me for help in this chat. Write help to see what I can do.'
BAD_CODE = 'That code is not valid or it has expired. Open Profile in the portal and get a new code.'
NO_FILE = 'I can read text and photos of a payment slip. I cannot read other files.'
PHOTO_LOST = 'I could not download your photo. Send it again, please.'
WAITING = 'Your payment slip is waiting for a staff member. Your message has been passed on, and a person will reply here.'
HANDLED = 'A staff member is handling this chat. Your message has been passed on, and the staff member will reply here.'


def new_code(con, user_id: str) -> str:
    con.execute('DELETE FROM link_codes WHERE user_id = ? OR expires < ?', (user_id, time.time()))
    while True:
        code = f'{secrets.randbelow(1_000_000):06d}'
        if con.execute('SELECT 1 FROM link_codes WHERE code = ?', (code,)).fetchone() is None:
            break
    con.execute('INSERT INTO link_codes VALUES (?,?,?)', (code, user_id, time.time() + CODE_MINUTES * 60))
    return code


def redeem(con, code: str, channel: str, external_id: str, chat_id: int):
    """Turns a valid code into a link. Returns the user, or None. A code works once."""
    row = con.execute('SELECT * FROM link_codes WHERE code = ? AND expires > ?', (code, time.time())).fetchone()
    if row is None:
        return None
    con.execute('DELETE FROM link_codes WHERE code = ?', (code,))
    con.execute('DELETE FROM channel_links WHERE user_id = ? AND channel = ?', (row['user_id'], channel))  # one account for each channel
    con.execute('DELETE FROM channel_links WHERE channel = ? AND external_id = ?', (channel, external_id))
    con.execute('INSERT INTO channel_links (user_id, channel, external_id, chatwoot_conversation_id, linked_at) VALUES (?,?,?,?,?)',
                (row['user_id'], channel, external_id, chat_id, iso(now())))
    return con.execute('SELECT * FROM users WHERE id = ?', (row['user_id'],)).fetchone()


async def handle(payload: dict) -> None:
    """One event from Chatwoot. Only a new message of a user is of interest."""
    if payload.get('event') != 'message_created' or payload.get('message_type') not in ('incoming', 0) or payload.get('private'):
        return
    conv = payload.get('conversation') or {}
    channel = CHANNELS.get(conv.get('channel') or '')
    if channel is None or conv.get('id') is None:
        return
    chat_id = int(conv['id'])
    external_id = str((conv.get('contact_inbox') or {}).get('source_id') or (payload.get('sender') or {}).get('id') or '')
    if not external_id:
        return
    text = (payload.get('content') or '').strip()
    attachments = payload.get('attachments') or []

    with db() as con:
        link = con.execute('SELECT * FROM channel_links WHERE channel = ? AND external_id = ?', (channel, external_id)).fetchone()
        if link is None:
            code = re.search(r'\b(\d{6})\b', text) if re.match(r'(?i)\s*(/start\s+)?(link|code)?\s*\d{6}\s*$', text) else None
            user = redeem(con, code.group(1), channel, external_id, chat_id) if code else None
            await chatwoot.send(chat_id, LINKED.format(name=user['name']) if user else BAD_CODE if code else INTRO)
            return
        con.execute('UPDATE channel_links SET chatwoot_conversation_id = ? WHERE id = ?', (chat_id, link['id']))
        user = con.execute('SELECT * FROM users WHERE id = ?', (link['user_id'],)).fetchone()

        file_id = None
        if attachments:
            image = next((a for a in attachments if a.get('file_type') == 'image' and a.get('data_url')), None)
            if image is None or user['role'] != 'student':
                await chatwoot.send(chat_id, NO_FILE)
                return
            data = await chatwoot.download(image['data_url'])
            mime = sniff_image(data or b'')
            if not data or mime is None or len(data) > 5 * 1024 * 1024:
                await chatwoot.send(chat_id, PHOTO_LOST)
                return
            file_id = store_image(user['id'], image.get('extension') and f"photo.{image['extension']}" or 'photo', mime, data)
        messages = await engine.take_turn(con, kind_of(user), user, text or 'Here is my payment slip.', file_id, channel=channel)
        replies = [m['body'] for m in messages if m['sender'] == 'assistant']
        if not replies:
            replies = paused_notice(con, kind_of(user), user)
    for body in replies:
        await chatwoot.send(chat_id, body)
    await mirror.send_all_async(user['id'], channel, mirror.lines(channel, text, replies, bool(attachments)))  # the other chat apps show the same conversation


def paused_notice(con, kind: str, user) -> list[str]:
    """While a person owns the chat the assistant stays silent, so a channel user gets one line that says why. One line for each pause, not for each message."""
    conv = engine.conversation(con, kind, user)
    if conv['owner'] == 'assistant':
        return []
    last = con.execute("SELECT sender, data FROM messages WHERE conversation_id = ? AND sender != 'user' ORDER BY id DESC LIMIT 1", (conv['id'],)).fetchone()
    if last is not None and last['sender'] == 'system' and 'paused_notice' in (last['data'] or ''):
        return []
    text = WAITING if conv['owner'] == 'waiting' else HANDLED
    engine.add_message(con, conv['id'], 'system', None, text, data={'kind': 'paused_notice'})
    return [text]


def push(con, user_id: str, text: str) -> int:
    """Writes first: sends a message to every channel that the user linked. Returns how many were sent."""
    rows = con.execute('SELECT chatwoot_conversation_id FROM channel_links WHERE user_id = ? AND chatwoot_conversation_id IS NOT NULL', (user_id,)).fetchall()
    return sum(chatwoot.send_sync(r['chatwoot_conversation_id'], text) for r in rows)


def relay_staff(con, student_id: str, conversation_id: int, text: str) -> bool:
    """A reply of a staff member goes to every chat app that the student linked, because the student may read any of them. The web chat shows it by itself."""
    return any([chatwoot.send_sync(cid, text) for cid in mirror.targets(con, student_id)])


def channel_of(con, conversation_id: int) -> str:
    last = con.execute("SELECT channel FROM messages WHERE conversation_id = ? AND sender = 'user' ORDER BY id DESC LIMIT 1", (conversation_id,)).fetchone()
    return LABEL.get(last['channel'], 'Web chat') if last else 'Web chat'
