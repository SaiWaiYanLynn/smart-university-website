"""Small helpers that several parts use."""
import json
from datetime import datetime

from .config import now
from .db import iso


def parse(s: str) -> datetime:
    return datetime.fromisoformat(s)


def day_label(dt: datetime) -> str:
    return f'{dt.day} {dt.strftime("%B")}'


def when_label(dt: datetime) -> str:
    return f'{dt.strftime("%a")} {dt.strftime("%H:%M")}'


def time_range(start: datetime, end: datetime) -> str:
    return f'{start.strftime("%H:%M")} to {end.strftime("%H:%M")}'


def long_day(dt: datetime) -> str:
    return f'{dt.strftime("%A")} {dt.day} {dt.strftime("%B")}'


def audit(con, actor, action: str, target: str, detail: str) -> None:
    """Writes one audit record. Every write and every refused call goes through here."""
    con.execute('INSERT INTO audit (at, actor_id, actor_name, action, target, detail) VALUES (?,?,?,?,?,?)',
                (iso(now()), actor['id'], actor['name'], action, target, detail))


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)
