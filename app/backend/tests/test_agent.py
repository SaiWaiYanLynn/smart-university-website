"""The LangGraph supervisor, with a fake model service. No test calls the real model."""
import asyncio
import json

import httpx
import pytest

from thales import brains
from thales.config import settings
from thales.tools import tools_for

from .conftest import model_reply


@pytest.fixture(autouse=True)
def key():
    old = settings.openrouter_api_key, settings.openrouter_model
    settings.openrouter_api_key, settings.openrouter_model = 'test-key', 'vendor/test-model:free'
    brains._spent.update(day='', calls=0)
    yield
    settings.openrouter_api_key, settings.openrouter_model = old


def decide(handler, role='student', text='hello', history=None):
    user = {'role': role, 'name': 'Wai Yan Lynn' if role == 'student' else 'Siriporn K.'}
    ctx = brains.Context(user=user, history=history or [{'sender': 'user', 'body': text, 'data': None}], tools=tools_for(role))
    return asyncio.run(brains.LiveBrain(httpx.MockTransport(handler)).decide(ctx))


def test_the_model_gets_the_key_the_model_name_and_only_the_tools_of_the_role():
    seen = {}

    def handler(request):
        seen['auth'], seen['body'] = request.headers['authorization'], json.loads(request.content)
        return httpx.Response(200, json=model_reply(content='Hello.'))

    decide(handler, role='student')
    names = {t['function']['name'] for t in seen['body']['tools']}
    assert seen['auth'] == 'Bearer test-key' and seen['body']['model'] == 'vendor/test-model:free'
    assert 'propose_booking' in names and 'search_handbook' in names and 'propose_record_payment' not in names
    assert seen['body']['messages'][0]['role'] == 'system' and 'Wai Yan Lynn' in seen['body']['messages'][0]['content']
    decide(handler, role='staff')
    assert 'propose_record_payment' in {t['function']['name'] for t in seen['body']['tools']} and 'propose_booking' not in {t['function']['name'] for t in seen['body']['tools']}


def test_a_tool_call_becomes_a_decision_and_the_validator_cleans_the_arguments():
    out = decide(lambda r: httpx.Response(200, json=model_reply(tool='find_free_rooms', args={'people': 4, 'date': '2026-12-17', 'part_of_day': 'none', 'made_up': 'x'})))
    assert isinstance(out, brains.ToolCall) and out.name == 'find_free_rooms'
    assert out.args == {'people': 4, 'date': '2026-12-17'}  # the empty word and the unknown name are gone


def test_a_plain_answer_becomes_a_reply_without_markdown_marks():
    out = decide(lambda r: httpx.Response(200, json=model_reply(content='**Hello** `Wai`, I can help.')))
    assert isinstance(out, brains.Reply) and out.text == 'Hello Wai, I can help.'


def test_a_tool_that_the_role_does_not_have_still_reaches_the_engine_which_refuses_it():
    out = decide(lambda r: httpx.Response(200, json=model_reply(tool='propose_record_payment', args={'student_no': '67111411'})), role='student')
    assert out.name == 'propose_record_payment'  # the engine logs blocked.tool and says no


@pytest.mark.parametrize('status, words', [(429, 'limit is reached'), (500, 'answered 500'), (401, 'answered 401')])
def test_every_failure_of_the_service_becomes_unavailable_and_costs_one_call_only(status, words):
    calls = []

    def handler(request):
        calls.append(1)
        return httpx.Response(status, json={'error': {'message': 'no'}})

    with pytest.raises(brains.BrainUnavailable, match=words):
        decide(handler)
    assert len(calls) == 1  # no hidden retry


def test_a_broken_connection_and_an_empty_answer_become_unavailable():
    def down(request):
        raise httpx.ConnectError('down')

    with pytest.raises(brains.BrainUnavailable, match='could not be reached'):
        decide(down)
    with pytest.raises(brains.BrainUnavailable, match='empty answer'):
        decide(lambda r: httpx.Response(200, json=model_reply(content='')))


def test_without_a_key_no_call_is_made():
    settings.openrouter_api_key = ''
    with pytest.raises(brains.BrainUnavailable, match='No model key'):
        decide(lambda r: pytest.fail('a call was made'))


def test_the_engine_shows_in_the_trace_that_a_langgraph_supervisor_decided(client):
    from thales import engine
    from tests.conftest import sign_in
    settings.assistant_mode = 'live'
    engine.LiveBrain = lambda: brains.LiveBrain(httpx.MockTransport(lambda r: httpx.Response(200, json=model_reply(tool='my_balance', args={}))))
    try:
        h = sign_in(client)
        msgs = client.post('/api/assistant/messages', headers=h, json={'text': 'how much do i owe'}).json()['messages']
    finally:
        engine.LiveBrain = brains.LiveBrain
        settings.assistant_mode = 'scripted'
    answer = [m for m in msgs if m['sender'] == 'assistant'][-1]
    assert '12,500 THB' in answer['body'] and answer['mode'] == 'live'
    assert answer['trace'][0]['text'] == 'LangGraph supervisor, model vendor/test-model:free, chose the next step'
