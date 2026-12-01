"""Mock sign-in. The prototype has demo accounts and a shared demo password. No real identity provider is used."""
import secrets
import sqlite3
import time

from fastapi import Depends, Header, HTTPException

from .db import connect

_tokens: dict[str, str] = {}
_fails: dict[str, tuple[int, float]] = {}  # username -> (wrong tries, time of the last one)
MAX_TRIES = 3
LOCK_SECONDS = 60


class LoginRefused(Exception):
    def __init__(self, message: str, tries_left: int, locked: bool = False):
        super().__init__(message)
        self.message, self.tries_left, self.locked = message, tries_left, locked


def login(username: str, password: str) -> tuple[str, sqlite3.Row]:
    """Signs in with the username (student ID or staff handle) and the demo password. Raises LoginRefused."""
    key = username.strip().lower()
    count, last = _fails.get(key, (0, 0.0))
    if count >= MAX_TRIES and time.monotonic() - last < LOCK_SECONDS:
        raise LoginRefused('Too many wrong tries. Wait one minute and try again.', 0, True)
    if count >= MAX_TRIES:
        count = 0
    con = connect()
    try:
        row = con.execute('SELECT * FROM users WHERE lower(username) = ? OR lower(email) = ?', (key, key)).fetchone()
    finally:
        con.close()
    if row is None or row['password'] != password:
        _fails[key] = (count + 1, time.monotonic())
        left = MAX_TRIES - (count + 1)
        raise LoginRefused('The username or the password is not correct.', left, left == 0)
    _fails.pop(key, None)
    token = secrets.token_urlsafe(24)
    _tokens[token] = row['id']
    return token, row


def reset_state() -> None:
    _tokens.clear()
    _fails.clear()


def logout(token: str) -> None:
    _tokens.pop(token, None)


def current_user(authorization: str | None = Header(default=None)) -> sqlite3.Row:
    token = (authorization or '').removeprefix('Bearer ').strip()
    uid = _tokens.get(token)
    if not uid:
        raise HTTPException(401, 'Please sign in again.')
    con = connect()
    try:
        row = con.execute('SELECT * FROM users WHERE id = ?', (uid,)).fetchone()
    finally:
        con.close()
    if row is None:
        raise HTTPException(401, 'Please sign in again.')
    return row


def require_role(*roles: str):
    def dep(user: sqlite3.Row = Depends(current_user)) -> sqlite3.Row:
        if user['role'] not in roles:
            raise HTTPException(403, 'This account cannot use this part.')
        return user
    return dep
