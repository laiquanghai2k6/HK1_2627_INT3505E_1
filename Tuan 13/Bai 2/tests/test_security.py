from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app_secure import create_app


@pytest.fixture
def api(tmp_path):
    app = create_app({'TESTING': True, 'JWT_SECRET': 'test-secret-that-is-at-least-32-characters',
                      'DATABASE_URL': f'sqlite:///{tmp_path / "items.db"}',
                      'LIMITER_STORAGE_URI': 'memory://', 'HTTPS_ONLY': False})
    return app.test_client()


def token(sub='hai', exp=None):
    return jwt.encode({'sub': sub, 'exp': exp or datetime.now(timezone.utc) + timedelta(hours=1)},
                      'test-secret-that-is-at-least-32-characters', algorithm='HS256')


def test_four_protections_and_crud(api):
    assert api.post('/items', json={'name': 'book'}).status_code == 401
    assert api.post('/items', json={'name': 'book'}, headers={'Authorization': 'Bearer bad'}).status_code == 401
    expired = token(exp=datetime.now(timezone.utc) - timedelta(seconds=1))
    assert api.post('/items', json={'name': 'book'}, headers={'Authorization': 'Bearer ' + expired}).status_code == 401
    headers = {'Authorization': 'Bearer ' + token()}
    invalid = api.post('/items', json={'name': ''}, headers=headers)
    assert invalid.status_code == 400
    created = api.post('/items', json={'name': 'book'}, headers=headers)
    assert created.status_code == 201
    assert created.headers['X-Content-Type-Options'] == 'nosniff'
    assert created.headers['Cache-Control'] == 'no-store'
    item_id = created.json['id']
    assert api.get(f'/items/{item_id}', headers={'Authorization': 'Bearer ' + token('other')}).status_code == 404
    assert api.patch(f'/items/{item_id}', json={'name': 'new'}, headers=headers).status_code == 200
    assert api.delete(f'/items/{item_id}', headers=headers).status_code == 204
    for _ in range(8):
        assert api.post('/items', json={'name': 'x'}, headers=headers).status_code == 201
    assert api.post('/items', json={'name': 'x'}, headers=headers).status_code == 429
