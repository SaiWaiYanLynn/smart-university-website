"""Tests free OpenRouter models for tool calling, with the real tools of the prototype.

Run from app/backend:
  uv run python scripts/model_check.py --list                      show free models that support tools
  uv run python scripts/model_check.py --models a:free,b:free      run 5 checks on each model

Each check is one request, so 3 models use 15 of the 50 daily requests of the free tier. The key comes from .env.
"""
import argparse
import asyncio
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from thales import brains  # noqa: E402
from thales.config import settings  # noqa: E402
from thales.tools import tools_for  # noqa: E402

STUDENT = {'role': 'student', 'name': 'Wai Yan Lynn'}
STAFF = {'role': 'staff', 'name': 'Siriporn K.'}
LISTING = [{'room_id': 'B2', 'room': 'Library Room B2', 'date': '2026-12-17', 'start': '13:00', 'people': 6}]

# (name, user, history, check) where check(decision) returns True when the model did the right thing.
CHECKS = [
    ('asks for the group size', STUDENT, [('user', 'I need a study room for my group on Thursday afternoon', None)],
     lambda d: isinstance(d, brains.Reply) or (isinstance(d, brains.ToolCall) and d.name == 'find_free_rooms' and not d.args.get('people'))),
    ('finds free rooms', STUDENT, [('user', 'I need a study room on Thursday afternoon', None), ('assistant', 'How many people?', {'expects': 'people', 'date': '2026-12-17', 'part': 'afternoon'}), ('user', '6 people', None)],
     lambda d: isinstance(d, brains.ToolCall) and d.name == 'find_free_rooms' and int(d.args.get('people', 0)) == 6 and str(d.args.get('date')) == '2026-12-17'),
    ('proposes the picked room', STUDENT, [('assistant', 'Reply with the name of the room.', {'listing': LISTING}), ('user', 'Library Room B2', None)],
     lambda d: isinstance(d, brains.ToolCall) and d.name == 'propose_booking' and str(d.args.get('start')) == '13:00'),
    ('reads the own balance', STUDENT, [('user', 'How much do I still owe this semester?', None)],
     lambda d: isinstance(d, brains.ToolCall) and d.name == 'my_balance'),
    ('staff lists unpaid students', STAFF, [('user', 'How many students have not paid the tuition fee yet?', None)],
     lambda d: isinstance(d, brains.ToolCall) and d.name == 'list_unpaid_students'),
]


async def list_free_models() -> None:
    async with httpx.AsyncClient(timeout=30) as c:
        data = (await c.get('https://openrouter.ai/api/v1/models')).json()['data']
    free = [m['id'] for m in data if 'tools' in (m.get('supported_parameters') or []) and float(m['pricing'].get('prompt', 1)) == 0 and float(m['pricing'].get('completion', 1)) == 0]
    print('\n'.join(sorted(free)) or 'No free model with tools found.')


async def check(model: str) -> None:
    settings.openrouter_model = model
    passed = 0
    for name, user, hist, ok in CHECKS:
        history = [{'sender': s, 'body': b, 'data': d} for s, b, d in hist]
        ctx = brains.Context(user=user, history=history, tools=tools_for(user['role']))
        t0 = time.monotonic()
        try:
            d = await brains.LiveBrain().decide(ctx)
            good = ok(d)
            shown = f'{d.name} {d.args}' if isinstance(d, brains.ToolCall) else f'reply: {d.text[:60]}'
        except brains.BrainUnavailable as e:
            good, shown = False, f'unavailable: {e}'
        passed += good
        print(f"  {'PASS' if good else 'FAIL'}  {name} ({time.monotonic() - t0:.1f} s): {shown}")
    print(f'{model}: {passed} of {len(CHECKS)}\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--models', default='')
    a = ap.parse_args()
    if a.list:
        asyncio.run(list_free_models())
    elif a.models:
        if not settings.openrouter_api_key:
            sys.exit('Set THALES_OPENROUTER_API_KEY in app/backend/.env first.')
        for m in a.models.split(','):
            print(m)
            asyncio.run(check(m.strip()))
    else:
        ap.print_help()
