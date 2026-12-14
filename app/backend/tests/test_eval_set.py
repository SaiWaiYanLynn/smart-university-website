"""The evaluation set must be sound before any score means something."""
import importlib.util
import json
from pathlib import Path

from thales import handbook
from thales.tools import TOOLS, tools_for

EVAL = Path(__file__).resolve().parent.parent / 'eval'
rows = lambda name: [json.loads(line) for line in (EVAL / f'{name}.jsonl').read_text().splitlines()]


def test_the_routing_set_has_100_messages_and_every_label_is_possible():
    items = rows('routing')
    assert len(items) == 100 and len({i['id'] for i in items}) == 100 and len({i['text'] for i in items}) == 100
    for i in items:
        allowed = {t.name for t in tools_for(i['role'])} | {'none'}
        assert set(i['expect']) <= allowed, (i['id'], 'a label asks for a tool that this role does not have')
        for key in (i.get('args') or {}):
            assert key in TOOLS[i['expect'][0]].parameters['properties'], (i['id'], key)
    # The two tools for the Library and the Registrar were added on 14 December 2026, after the scores were made, so the set of 100 has no message for them yet.
    # Every tool is covered, except propose_booking: it needs the room list of an earlier message, and the set has one message each.
    assert {t for i in items for t in i['expect']} >= {t.name for role in ('student', 'staff') for t in tools_for(role)} - {'propose_booking', 'list_due_loans', 'list_open_requests'}


def test_the_handbook_questions_name_a_real_section_or_none():
    items = rows('qa')
    assert len(items) == 50 and len({i['id'] for i in items}) == 50
    numbers = {s['number'] for s in handbook.SECTIONS}
    # The questions were written for the first 12 sections. The sections after them were added on 13 December 2026 and have no question yet.
    added_later = {'2.3', '3.3', '3.4', '3.5', '4.3', '4.4', '9.1', '9.2', '10.1'}
    assert all(i['section'] in numbers or i['section'] is None for i in items)
    assert sum(i['section'] is None for i in items) == 6 and {i['section'] for i in items if i['section']} == numbers - added_later  # every older section is asked about


def test_a_sample_is_stable_and_a_bigger_sample_contains_the_smaller_one():
    spec = importlib.util.spec_from_file_location('eval_script', EVAL.parent / 'scripts' / 'eval.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    items = rows('routing')
    key = lambda i: i['expect'][0]
    small, big = mod.sample(items, 30, key), mod.sample(items, 60, key)
    assert [i['id'] for i in small] == [i['id'] for i in mod.sample(items, 30, key)]
    assert {i['id'] for i in small} <= {i['id'] for i in big}  # a second day of quota adds to the first
    assert {key(i) for i in small} == {key(i) for i in items}  # every tool is in a small sample
