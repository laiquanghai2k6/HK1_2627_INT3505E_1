from flask import Flask

app = Flask(__name__)


@app.post('/items')
def create_item():
    return {'id': 42, 'name': 'book'}, 201
