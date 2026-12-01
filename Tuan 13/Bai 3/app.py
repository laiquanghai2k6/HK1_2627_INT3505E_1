import os
import time

from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
# One worker in Compose; multiprocess registry is needed if Gunicorn worker count rises.
metrics = PrometheusMetrics(app, path='/metrics', group_by='endpoint')


@app.get('/health')
def health():
    return 'ok', 200


@app.post('/orders')
def create_order():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get('account_id'), str) or not body['account_id'].strip():
        return jsonify(error='account_id is required'), 400
    if os.getenv('DEMO_FAILURE') == '1' and body['account_id'] == 'fail':
        return jsonify(error='simulated failure'), 503
    time.sleep(0.025)
    return jsonify(id=42, account_id=body['account_id']), 201
