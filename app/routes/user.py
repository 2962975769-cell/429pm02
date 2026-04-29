from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models import User, Community, UserProfile
from app.services import user_service, auth_service
from app.schemas import (
    user_schema, 
    user_login_schema, 
    user_update_schema,
    users_schema
)
from datetime import timedelta
from marshmallow import ValidationError

user_bp = Blueprint('user', __name__)


@user_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    try:
        validated_data = user_schema.load(data)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    if User.query.filter_by(username=validated_data['username']).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(email=validated_data['email']).first():
        return jsonify({'error': '邮箱已被注册'}), 400
    
    try:
        user = user_service.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            real_name=validated_data.get('real_name'),
            phone=validated_data.get('phone'),
            community_id=validated_data.get('community_id')
        )
    except Exception as e:
        return jsonify({'error': f'注册失败: {str(e)}'}), 500
    
    access_token = create_access_token(identity=user.id, expires_delta=timedelta(days=7))
    
    user_data = user_service.get_user_with_profile(user.id)
    
    return jsonify({
        'message': '注册成功',
        'access_token': access_token,
        'user': user_data
    }), 201


@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    try:
        validated_data = user_login_schema.load(data)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    user = user_service.get_user_by_email(validated_data['email'])
    
    if not user:
        return jsonify({'error': '邮箱或密码错误'}), 401
    
    if not auth_service.verify_password(validated_data['password'], user.password_hash):
        return jsonify({'error': '邮箱或密码错误'}), 401
    
    access_token = create_access_token(identity=user.id, expires_delta=timedelta(days=7))
    
    user_data = user_service.get_user_with_profile(user.id)
    
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': user_data
    }), 200


@user_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    
    user_data = user_service.get_user_with_profile(user_id)
    if not user_data:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify(user_data), 200


@user_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    try:
        validated_data = user_update_schema.load(data)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    user = user_service.get_user_by_id(user_id)
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    if 'avatar' in validated_data:
        user.avatar = validated_data['avatar']
    if 'bio' in validated_data:
        user.bio = validated_data['bio']
    if 'community_id' in validated_data and validated_data['community_id']:
        community = Community.query.get(validated_data['community_id'])
        if community:
            user.community_id = validated_data['community_id']
    
    profile_data = {}
    if 'real_name' in validated_data:
        profile_data['real_name'] = validated_data['real_name']
    if 'phone' in validated_data:
        profile_data['phone'] = validated_data['phone']
    
    if profile_data:
        user_service.update_user_profile(user_id, **profile_data)
    
    db.session.commit()
    
    user_data = user_service.get_user_with_profile(user_id)
    
    return jsonify({
        'message': '个人信息更新成功',
        'user': user_data
    }), 200


@user_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    current_user_id = get_jwt_identity()
    
    user_data = user_service.get_user_with_profile(user_id)
    if not user_data:
        return jsonify({'error': '用户不存在'}), 404
    
    if user_id != current_user_id:
        user_data.pop('email', None)
        user_data.pop('phone', None)
        user_data.pop('real_name', None)
    
    return jsonify(user_data), 200


@user_bp.route('/become-chef', methods=['POST'])
@jwt_required()
def become_chef():
    user_id = get_jwt_identity()
    
    success = user_service.become_chef(user_id)
    
    if not success:
        user = user_service.get_user_by_id(user_id)
        if user and user.is_food_chef:
            return jsonify({'error': '您已经是厨艺达人了'}), 400
        return jsonify({'error': '用户不存在'}), 404
    
    user_data = user_service.get_user_with_profile(user_id)
    
    return jsonify({
        'message': '恭喜您成为厨艺达人！',
        'user': user_data
    }), 200


@user_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('old_password') or not data.get('new_password'):
        return jsonify({'error': '请提供原密码和新密码'}), 400
    
    success, message = user_service.change_password(
        user_id,
        data['old_password'],
        data['new_password']
    )
    
    if not success:
        return jsonify({'error': message}), 400
    
    return jsonify({'message': message}), 200
