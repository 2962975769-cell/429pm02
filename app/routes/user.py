from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models import User, Community
from datetime import timedelta

user_bp = Blueprint('user', __name__)


@user_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'error': '请提供用户名、邮箱和密码'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': '邮箱已被注册'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        real_name=data.get('real_name'),
        phone=data.get('phone')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    access_token = create_access_token(identity=user.id, expires_delta=timedelta(days=7))
    
    return jsonify({
        'message': '注册成功',
        'access_token': access_token,
        'user': user.to_dict(include_sensitive=True)
    }), 201


@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': '请提供邮箱和密码'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': '邮箱或密码错误'}), 401
    
    access_token = create_access_token(identity=user.id, expires_delta=timedelta(days=7))
    
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': user.to_dict(include_sensitive=True)
    }), 200


@user_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    return jsonify(user.to_dict(include_sensitive=True)), 200


@user_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    
    if data.get('real_name'):
        user.real_name = data['real_name']
    if data.get('phone'):
        user.phone = data['phone']
    if data.get('avatar'):
        user.avatar = data['avatar']
    if data.get('bio'):
        user.bio = data['bio']
    if data.get('community_id'):
        community = Community.query.get(data['community_id'])
        if community:
            user.community_id = data['community_id']
    
    db.session.commit()
    
    return jsonify({
        'message': '个人信息更新成功',
        'user': user.to_dict(include_sensitive=True)
    }), 200


@user_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    
    return jsonify(user.to_dict()), 200


@user_bp.route('/become-chef', methods=['POST'])
@jwt_required()
def become_chef():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    if user.is_food_chef:
        return jsonify({'error': '您已经是厨艺达人了'}), 400
    
    user.is_food_chef = True
    db.session.commit()
    
    return jsonify({
        'message': '恭喜您成为厨艺达人！',
        'user': user.to_dict(include_sensitive=True)
    }), 200
