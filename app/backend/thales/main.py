import mimetypes
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import auth, db, rights
from .config import now, restart_clock, settings
from .routes_channels import router as channels_router
from .routes_chat import router as chat_router
from .routes_instructor import router as instructor_router
from .routes_staff import router as staff_router
from .routes_student import router as student_router

# Some server images do not know webp, so the browser would get a generic file type.
mimetypes.add_type('image/webp', '.webp')

@asynccontextmanager
async def lifespan(_app):
    db.init()
    yield


app = FastAPI(title='Thales University prototype', description='Sample data only.', lifespan=lifespan)


class LoginIn(BaseModel):
    username: str
    password: str


def user_json(u) -> dict:
    return {'id': u['id'], 'name': u['name'], 'role': u['role'], 'initials': u['initials'], 'email': u['email'],
            'username': u['username'], 'student_no': u['student_no'], 'program': u['program'], 'year': u['year'], 'unit': u['unit'],
            'rights': rights.describe(u) if u['role'] in ('staff', 'instructor') else None}


@app.post('/api/login')
def login(body: LoginIn):
    try:
        token, row = auth.login(body.username, body.password)
    except auth.LoginRefused as e:
        raise HTTPException(429 if e.locked and e.tries_left == 0 and 'Too many' in e.message else 401,
                            {'message': e.message, 'tries_left': e.tries_left})
    return {'token': token, 'user': user_json(row)}


@app.post('/api/logout')
def logout(authorization: str | None = Header(default=None)):
    auth.logout((authorization or '').removeprefix('Bearer ').strip())
    return {'ok': True}


@app.get('/api/me')
def me(user=Depends(auth.current_user)):
    return user_json(user)


@app.get('/api/health')
def health():
    return {'ok': True, 'demo_now': now().isoformat(timespec='seconds'), 'assistant_mode': settings.assistant_mode}


@app.post('/api/demo/reset')
def reset(x_reset_key: str | None = Header(default=None)):
    """Puts all sample data back to its start. Used before a demonstration and by the tests."""
    if not settings.allow_reset and not (settings.reset_key and secrets.compare_digest(x_reset_key or '', settings.reset_key)):
        raise HTTPException(403, 'A reset is not allowed on this server.')
    db.init(reset=True)
    auth.reset_state()
    restart_clock()
    return {'ok': True}


app.include_router(student_router)
app.include_router(chat_router)
app.include_router(staff_router)
app.include_router(instructor_router)
app.include_router(channels_router)

# A container serves the built website from the same address as the API. On a laptop the Vite server does it instead.
_site = Path(settings.frontend_dir) if settings.frontend_dir else None
if _site and _site.is_dir():
    app.mount('/assets', StaticFiles(directory=_site / 'assets'), name='assets')

    @app.get('/{path:path}', include_in_schema=False)
    def website(path: str):
        if path.startswith('api/'):
            raise HTTPException(404, 'This address does not exist.')
        file = (_site / path).resolve()
        if path and file.is_file() and _site.resolve() in file.parents:
            return FileResponse(file)
        if Path(path).suffix:
            raise HTTPException(404, 'This file does not exist.')
        return FileResponse(_site / 'index.html')
