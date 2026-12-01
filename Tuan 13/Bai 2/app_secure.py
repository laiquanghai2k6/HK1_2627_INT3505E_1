"""API sách Tuần 6 thu gọn thành CRUD có xác thực, hardening và SQL tham số."""
import os
import sqlite3
from contextlib import closing
from functools import wraps
from pathlib import Path

import jwt
from flask import Flask, g, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman


def create_app(config=None):
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.config.update(
        JWT_SECRET=os.environ.get('JWT_SECRET'),
        DATABASE_URL=os.environ.get('DATABASE_URL'),
        LIMITER_STORAGE_URI=os.environ.get('LIMITER_STORAGE_URI', 'memory://'),
        HTTPS_ONLY=os.environ.get('HTTPS_ONLY', '1') == '1',
        DEBUG=False,
    )
    if config:
        app.config.update(config)
    secret = app.config['JWT_SECRET']
    if not secret or len(secret) < 32:
        raise RuntimeError('JWT_SECRET must be set to at least 32 characters')
    db_url = app.config['DATABASE_URL']
    if not db_url or not db_url.startswith('sqlite:///'):
        raise RuntimeError('DATABASE_URL must start with sqlite:///')
    db_path = Path(db_url[len('sqlite:///'):]).resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT NOT NULL, name TEXT NOT NULL)')
        conn.commit()

    Talisman(app, force_https=app.config['HTTPS_ONLY'], strict_transport_security=True,
             content_security_policy={"default-src": "'none'"})

    def verify_token():
        value = request.headers.get('Authorization', '')
        if not value.startswith('Bearer '):
            return None
        try:
            claims = jwt.decode(value[7:], secret, algorithms=['HS256'], options={'require': ['sub', 'exp']})
            return claims if isinstance(claims.get('sub'), str) and claims['sub'] else None
        except jwt.PyJWTError:
            return None

    def client_key():
        claims = verify_token()
        return 'u:' + claims['sub'] if claims else 'ip:' + get_remote_address()

    limiter = Limiter(client_key, app=app, storage_uri=app.config['LIMITER_STORAGE_URI'],
                      default_limits=['200/hour'], headers_enabled=True)

    def jwt_required(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            claims = verify_token()
            if claims is None:
                return jsonify(err='missing or invalid token'), 401
            g.user = claims['sub']
            return fn(*args, **kwargs)
        return wrapped

    def valid_name(body):
        name = body.get('name') if isinstance(body, dict) else None
        return name.strip() if isinstance(name, str) and 1 <= len(name.strip()) <= 64 else None

    def connect():
        return sqlite3.connect(db_path)

    @app.after_request
    def no_sensitive_cache(resp):
        if request.path.startswith('/items'):
            resp.cache_control.no_store = True
        return resp

    @app.errorhandler(429)
    def rate_exceeded(error):
        return jsonify(err='too many requests'), 429

    @app.post('/items')
    @limiter.limit('10/minute')
    @jwt_required
    def create_item():
        name = valid_name(request.get_json(silent=True))
        if name is None:
            return jsonify(err='invalid name'), 400
        with closing(connect()) as conn:
            cursor = conn.execute('INSERT INTO items (owner, name) VALUES (?, ?)', (g.user, name))
            conn.commit()
            return jsonify(id=cursor.lastrowid, name=name), 201

    @app.get('/items/<int:item_id>')
    @jwt_required
    def get_item(item_id):
        with closing(connect()) as conn:
            row = conn.execute('SELECT id, name FROM items WHERE id = ? AND owner = ?', (item_id, g.user)).fetchone()
        return (jsonify(id=row[0], name=row[1]), 200) if row else (jsonify(err='not found'), 404)

    @app.patch('/items/<int:item_id>')
    @jwt_required
    def update_item(item_id):
        name = valid_name(request.get_json(silent=True))
        if name is None:
            return jsonify(err='invalid name'), 400
        with closing(connect()) as conn:
            cursor = conn.execute('UPDATE items SET name = ? WHERE id = ? AND owner = ?', (name, item_id, g.user))
            conn.commit()
        return (jsonify(id=item_id, name=name), 200) if cursor.rowcount else (jsonify(err='not found'), 404)

    @app.delete('/items/<int:item_id>')
    @jwt_required
    def delete_item(item_id):
        with closing(connect()) as conn:
            cursor = conn.execute('DELETE FROM items WHERE id = ? AND owner = ?', (item_id, g.user))
            conn.commit()
        return ('', 204) if cursor.rowcount else (jsonify(err='not found'), 404)

    return app


if __name__ == '__main__':
    create_app().run(port=5000)
