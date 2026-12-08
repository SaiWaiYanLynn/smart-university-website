"""Runs the S4 and T2 journeys against the live model with a fresh temporary database, and prints the answers and the time of each turn.
Uses about 5 requests of the free quota. Run from app/backend: uv run python scripts/live_smoke.py"""
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fastapi.testclient import TestClient  # noqa: E402

from thales.config import settings  # noqa: E402

settings.db_path = str(Path(tempfile.mkdtemp()) / 'smoke.db')
settings.demo_frozen = True
settings.assistant_mode = 'live'
if not settings.openrouter_api_key:
    sys.exit('Set THALES_OPENROUTER_API_KEY in app/backend/.env first.')
from thales.main import app  # noqa: E402

print('model:', settings.openrouter_model)
with TestClient(app) as c:
    c.post('/api/demo/reset')

    def sign(u):
        return {'Authorization': 'Bearer ' + c.post('/api/login', json={'username': u, 'password': 'thales'}).json()['token']}

    def say(h, text):
        t0 = time.monotonic()
        msgs = c.post('/api/assistant/messages', headers=h, json={'text': text}).json()['messages']
        a = [m for m in msgs if m['sender'] == 'assistant'][-1]
        print(f"\n> {text}\n[{a['mode']}, {time.monotonic() - t0:.1f} s] {a['body']}")
        return a

    w, s = sign('67111411'), sign('siriporn.k')
    say(w, 'I need a study room for my group on Thursday afternoon')
    say(w, '6 people')
    say(w, 'Library Room B2')
    say(w, 'yes')
    say(s, 'How many students have not paid the tuition fee yet?')
    say(s, 'Send them a reminder.')
