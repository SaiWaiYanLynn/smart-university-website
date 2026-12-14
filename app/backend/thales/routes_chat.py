"""The assistant chat (students and staff) and file upload."""
import secrets
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import auth, engine, mirror, rights
from .config import now, settings
from .db import db, iso

router = APIRouter(prefix='/api', tags=['chat'])
IMAGE_TYPES = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp'}
MAX_BYTES = 5 * 1024 * 1024


def kind_of(user) -> str:
    return 'student_chat' if user['role'] == 'student' else 'console_chat'


class MessageIn(BaseModel):
    text: str = Field(default='', max_length=1000)
    file_id: int | None = None


def owner_json(con, conv) -> dict:
    staff = con.execute('SELECT name, unit FROM users WHERE id = ?', (conv['staff_id'],)).fetchone() if conv['staff_id'] else None
    return {'owner': conv['owner'], 'staff_name': staff['name'] if staff else None, 'staff_unit': staff['unit'] if staff else None, 'reason': conv['reason']}


@router.get('/assistant')
def get_thread(user=Depends(auth.current_user), after: int = 0):
    with db() as con:
        conv = engine.conversation(con, kind_of(user), user)
        return {'conversation': owner_json(con, conv), 'messages': engine.thread(con, conv['id'], after),
                'mode': settings.assistant_mode, 'live': bool(settings.openrouter_api_key)}


@router.post('/assistant/messages')
async def post_message(body: MessageIn, background: BackgroundTasks, user=Depends(auth.current_user)):
    text = body.text.strip()
    if not text and body.file_id is None:
        raise HTTPException(422, 'Write a message first.')
    if body.file_id is not None and user['role'] != 'student':
        raise HTTPException(422, 'Staff cannot send a slip here.')
    with db() as con:
        if body.file_id is not None:
            f = con.execute('SELECT * FROM files WHERE id = ? AND owner_id = ?', (body.file_id, user['id'])).fetchone()
            if f is None:
                raise HTTPException(404, 'That file does not exist.')
        msgs = await engine.take_turn(con, kind_of(user), user, text or 'Here is my payment slip.', body.file_id)
        conv = engine.conversation(con, kind_of(user), user)
        background.add_task(mirror.send_all, user['id'], 'web', mirror.lines('web', text, [m['body'] for m in msgs if m['sender'] == 'assistant'], body.file_id is not None))
        return {'messages': msgs, 'conversation': owner_json(con, conv)}


@router.post('/assistant/reset')
def reset_thread(user=Depends(auth.current_user)):
    """Starts a new empty chat. Used before a demonstration. It does not undo any booking or payment."""
    with db() as con:
        conv = engine.conversation(con, kind_of(user), user)
        con.execute('DELETE FROM pending_actions WHERE conversation_id = ?', (conv['id'],))
        con.execute('DELETE FROM messages WHERE conversation_id = ?', (conv['id'],))
        con.execute("UPDATE conversations SET owner = 'assistant', staff_id = NULL, reason = NULL, handed_at = NULL WHERE id = ?", (conv['id'],))
    return {'ok': True}


def sniff_image(data: bytes) -> str | None:
    """The type of a photo from its first bytes, because a channel gives no reliable type."""
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'image/png'
    if data.startswith(b'\xff\xd8\xff'):
        return 'image/jpeg'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return 'image/webp'
    return None


def store_image(owner_id: str, name: str, mime: str, data: bytes) -> int:
    folder = Path(settings.upload_dir)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (secrets.token_hex(12) + IMAGE_TYPES[mime])
    path.write_bytes(data)
    with db() as con:
        return con.execute('INSERT INTO files (owner_id, name, path, mime, created_at) VALUES (?,?,?,?,?)',
                           (owner_id, name[:80], str(path), mime, iso(now()))).lastrowid


@router.post('/files')
async def upload(file: UploadFile, user=Depends(auth.require_role('student'))):
    mime = file.content_type or ''
    if mime not in IMAGE_TYPES:
        raise HTTPException(415, 'Send a photo as PNG, JPEG or WebP.')
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, 'The photo is bigger than 5 MB.')
    return {'id': store_image(user['id'], file.filename or 'photo', mime, data), 'name': file.filename, 'mime': mime}


@router.get('/files/{file_id}')
def get_file(file_id: int, user=Depends(auth.current_user)):
    with db() as con:
        f = con.execute('SELECT * FROM files WHERE id = ?', (file_id,)).fetchone()
        # Staff see a photo only while its chat is with Student Services.
        handed = con.execute("""SELECT 1 FROM messages m JOIN conversations c ON c.id = m.conversation_id
                                WHERE m.file_id = ? AND c.owner != 'assistant'""", (file_id,)).fetchone()
    if f is None or (f['owner_id'] != user['id'] and not (rights.can(user, 'chats') and handed)):
        raise HTTPException(404, 'That file does not exist.')
    return FileResponse(f['path'], media_type=f['mime'])
