import pytest
from fastapi.testclient import TestClient

from thales.config import settings


@pytest.fixture()
def client(tmp_path):
    settings.db_path = str(tmp_path / 'test.db')
    settings.demo_frozen = True
    from thales.main import app
    with TestClient(app) as c:
        c.post('/api/demo/reset')
        yield c


def sign_in(client, username='67111411', password='thales'):
    r = client.post('/api/login', json={'username': username, 'password': password})
    assert r.status_code == 200, r.text
    return {'Authorization': 'Bearer ' + r.json()['token']}


def model_reply(*, tool=None, args=None, content=None):
    """A chat completion in the format that OpenRouter and OpenAI send."""
    import json
    message = {'role': 'assistant', 'content': content}
    if tool:
        message['tool_calls'] = [{'id': 'call_1', 'type': 'function', 'function': {'name': tool, 'arguments': json.dumps(args or {})}}]
    return {'id': 'gen-1', 'object': 'chat.completion', 'created': 1, 'model': 'test-model',
            'choices': [{'index': 0, 'finish_reason': 'tool_calls' if tool else 'stop', 'message': message}],
            'usage': {'prompt_tokens': 10, 'completion_tokens': 5, 'total_tokens': 15}}
