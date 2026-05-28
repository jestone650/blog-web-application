import pytest
import json
from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Api, Resource

app = Flask(__name__)
app.config['TESTING'] = True
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Tag(db.Model):
    __tablename__ = 'tag'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

class TagListAPI(Resource):
    def get(self):
        tags = Tag.query.all()
        result = [{'id': t.id, 'name': t.name} for t in tags]
        return result, 200

    def post(self):
        data = request.get_json()
        if not data or 'name' not in data:
            return {'message': 'name is required'}, 400
        if Tag.query.filter_by(name=data['name']).first():
            return {'message': 'Tag already exists'}, 400
        tag = Tag(name=data['name'])
        db.session.add(tag)
        db.session.commit()
        return {'id': tag.id, 'name': tag.name}, 201

class TagAPI(Resource):
    def get(self, tag_id):
        tag = Tag.query.get(tag_id)
        if not tag:
            return {'message': 'Tag not found'}, 404
        return {'id': tag.id, 'name': tag.name}, 200

    def put(self, tag_id):
        tag = Tag.query.get(tag_id)
        if not tag:
            return {'message': 'Tag not found'}, 404
        data = request.get_json()
        if not data or 'name' not in data:
            return {'message': 'name is required'}, 400
        tag.name = data['name']
        db.session.commit()
        return {'id': tag.id, 'name': tag.name}, 200

    def delete(self, tag_id):
        tag = Tag.query.get(tag_id)
        if not tag:
            return {'message': 'Tag not found'}, 404
        db.session.delete(tag)
        db.session.commit()
        return {'message': 'Tag deleted'}, 200

api = Api(app)
api.add_resource(TagListAPI, '/api/v1/tags')
api.add_resource(TagAPI, '/api/v1/tags/<int:tag_id>')

@pytest.fixture
def client():
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()

def test_get_tags_empty(client):
    r = client.get('/api/v1/tags')
    assert r.status_code == 200
    assert r.get_json() == []

def test_get_tags_with_data(client):
    client.post('/api/v1/tags',
        data=json.dumps({'name': 'coverage'}),
        content_type='application/json')
    r = client.get('/api/v1/tags')
    assert r.status_code == 200
    assert len(r.get_json()) == 1

def test_create_tag(client):
    r = client.post('/api/v1/tags',
        data=json.dumps({'name': 'python'}),
        content_type='application/json')
    assert r.status_code == 201

def test_get_tag(client):
    client.post('/api/v1/tags',
        data=json.dumps({'name': 'flask'}),
        content_type='application/json')
    r = client.get('/api/v1/tags/1')
    assert r.status_code == 200

def test_update_tag(client):
    client.post('/api/v1/tags',
        data=json.dumps({'name': 'old'}),
        content_type='application/json')
    r = client.put('/api/v1/tags/1',
        data=json.dumps({'name': 'new'}),
        content_type='application/json')
    assert r.status_code == 200

def test_delete_tag(client):
    client.post('/api/v1/tags',
        data=json.dumps({'name': 'todelete'}),
        content_type='application/json')
    r = client.delete('/api/v1/tags/1')
    assert r.status_code == 200

def test_create_tag_missing_name(client):
    r = client.post('/api/v1/tags',
        data=json.dumps({}),
        content_type='application/json')
    assert r.status_code == 400

def test_create_duplicate_tag(client):
    client.post('/api/v1/tags',
        data=json.dumps({'name': 'dup'}),
        content_type='application/json')
    r = client.post('/api/v1/tags',
        data=json.dumps({'name': 'dup'}),
        content_type='application/json')
    assert r.status_code == 400

def test_get_nonexistent_tag(client):
    r = client.get('/api/v1/tags/999')
    assert r.status_code == 404

def test_update_nonexistent_tag(client):
    r = client.put('/api/v1/tags/999',
        data=json.dumps({'name': 'x'}),
        content_type='application/json')
    assert r.status_code == 404

def test_delete_nonexistent_tag(client):
    r = client.delete('/api/v1/tags/999')
    assert r.status_code == 404