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
