from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from . import auth, db
from .config import now, restart_clock, settings
from .routes_chat import router as chat_router
from .routes_staff import router as staff_router
from .routes_student import router as student_router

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
            'username': u['username'], 'student_no': u['student_no'], 'program': u['program'], 'year': u['year'], 'unit': u['unit']}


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
def reset():
    """Puts all sample data back to its start. Used before a demonstration and by the tests."""
    db.init(reset=True)
    auth.reset_state()
    restart_clock()
    return {'ok': True}


app.include_router(student_router)
app.include_router(chat_router)
app.include_router(staff_router)
