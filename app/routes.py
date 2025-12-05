from flask import Blueprint, request, jsonify
from . import db
from .models import Post

main = Blueprint('main', __name__)


@main.route('/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    
    ''' VALIDATION BLOCK '''
    if not data or 'title' not in data or 'content' not in data or 'category' not in data:
        return jsonify({"error": "Missing required fields: title, content, or category"}), 400
    # --------------------------------------------

    new_post = Post(
        title=data['title'],
        content=data['content'],
        category=data['category'],
        tags=",".join(data.get('tags', [])) # Using .get() to prevent crashes if the tags are missing
    )
    db.session.add(new_post)
    db.session.commit()
    return jsonify(new_post.to_dict()), 201


@main.route('/posts', methods=['GET'])
def get_posts():
    posts = Post.query.all()
    return jsonify([post.to_dict() for post in posts])


@main.route('/posts/<int:id>', methods=['GET'])
def get_single_post(id):
    post = Post.query.get_or_404(id)
    return jsonify(post.to_dict())  
@main.route('/posts/<int:id>', methods=['DELETE'])
def delete_post(id):
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    return '', 204

@main.route('/posts/<int:id>', methods=['PUT'])
def update_post(id):
    post = Post.query.get_or_404(id)
    data = request.get_json()

  
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    post.title = data.get('title', post.title)
    post.content = data.get('content', post.content)
    post.category = data.get('category', post.category)
    if 'tags' in data:
        post.tags = ",".join(data['tags'])
        
    db.session.commit()
    return jsonify(post.to_dict())