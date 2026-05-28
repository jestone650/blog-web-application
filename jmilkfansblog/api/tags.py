from flask import jsonify, request
from flask_restful import Resource
from jmilkfansblog.models.sqlalchemy.models import Tag
from jmilkfansblog.extensions import db

class TagListAPI(Resource):
    def get(self):
        """List all tags"""
        tags = Tag.query.all()
        return jsonify([{'id': t.id, 'name': t.name} for t in tags])

    def post(self):
        """Create a new tag"""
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
        """Get a single tag"""
        tag = Tag.query.get(tag_id)
        if not tag:
            return {'message': 'Tag not found'}, 404
        return {'id': tag.id, 'name': tag.name}, 200

    def put(self, tag_id):
        """Update a tag"""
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
        """Delete a tag"""
        tag = Tag.query.get(tag_id)
        if not tag:
            return {'message': 'Tag not found'}, 404
        db.session.delete(tag)
        db.session.commit()
        return {'message': 'Tag deleted'}, 200