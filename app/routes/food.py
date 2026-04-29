from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import FoodPosting, User, Community, FoodSafetyAgreement
from datetime import datetime, timedelta

food_bp = Blueprint('food', __name__)


@food_bp.route('/', methods=['GET'])
@jwt_required()
def get_food_listings():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    if not user.community_id:
        return jsonify({'error': '请先加入一个社区'}), 400
    
    status = request.args.get('status', 'active')
    food_type = request.args.get('food_type')
    is_blind_box = request.args.get('is_blind_box', type=bool)
    
    query = FoodPosting.query.filter_by(
        community_id=user.community_id,
        status=status
    )
    
    if food_type:
        query = query.filter_by(food_type=food_type)
    
    if is_blind_box is not None:
        query = query.filter_by(is_blind_box=is_blind_box)
    
    query = query.filter(
        db.or_(
            FoodPosting.expires_at.is_(None),
            FoodPosting.expires_at > datetime.utcnow()
        )
    )
    
    food_postings = query.order_by(FoodPosting.created_at.desc()).all()
    
    return jsonify([posting.to_dict() for posting in food_postings]), 200


@food_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_food_listings():
    user_id = get_jwt_identity()
    
    status = request.args.get('status')
    
    query = FoodPosting.query.filter_by(publisher_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    food_postings = query.order_by(FoodPosting.created_at.desc()).all()
    
    return jsonify([posting.to_dict() for posting in food_postings]), 200


@food_bp.route('/<int:posting_id>', methods=['GET'])
@jwt_required()
def get_food_posting(posting_id):
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    posting = FoodPosting.query.get_or_404(posting_id)
    
    if posting.community_id != user.community_id:
        return jsonify({'error': '您只能查看所在社区的美食发布'}), 403
    
    return jsonify(posting.to_dict()), 200


@food_bp.route('/', methods=['POST'])
@jwt_required()
def create_food_posting():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    if not user.community_id:
        return jsonify({'error': '请先加入一个社区'}), 400
    
    data = request.get_json()
    
    if not data or not data.get('title') or not data.get('description') or not data.get('food_type') or not data.get('quantity'):
        return jsonify({'error': '请提供完整的美食信息'}), 400
    
    safety_agreement = FoodSafetyAgreement.query.filter_by(
        user_id=user_id,
        is_active=True
    ).first()
    
    if not safety_agreement:
        return jsonify({'error': '请先签署食品安全承诺书才能发布美食'}), 400
    
    is_blind_box = data.get('is_blind_box', False)
    blind_box_type = data.get('blind_box_type') if is_blind_box else None
    
    expires_hours = data.get('expires_hours', 24)
    expires_at = datetime.utcnow() + timedelta(hours=expires_hours)
    
    posting = FoodPosting(
        title=data['title'],
        description=data['description'],
        food_type=data['food_type'],
        quantity=data['quantity'],
        unit=data.get('unit', '份'),
        images=data.get('images'),
        publisher_id=user_id,
        community_id=user.community_id,
        price_points=data.get('price_points', 0),
        is_blind_box=is_blind_box,
        blind_box_type=blind_box_type,
        status='active',
        expires_at=expires_at
    )
    
    db.session.add(posting)
    db.session.commit()
    
    return jsonify({
        'message': '美食发布成功',
        'posting': posting.to_dict()
    }), 201


@food_bp.route('/<int:posting_id>', methods=['PUT'])
@jwt_required()
def update_food_posting(posting_id):
    user_id = get_jwt_identity()
    posting = FoodPosting.query.get_or_404(posting_id)
    
    if posting.publisher_id != user_id:
        return jsonify({'error': '您只能修改自己发布的美食'}), 403
    
    data = request.get_json()
    
    if data.get('title'):
        posting.title = data['title']
    if data.get('description'):
        posting.description = data['description']
    if data.get('quantity') is not None:
        posting.quantity = data['quantity']
    if data.get('unit'):
        posting.unit = data['unit']
    if data.get('images'):
        posting.images = data['images']
    if data.get('price_points') is not None:
        posting.price_points = data['price_points']
    
    db.session.commit()
    
    return jsonify({
        'message': '美食信息更新成功',
        'posting': posting.to_dict()
    }), 200


@food_bp.route('/<int:posting_id>', methods=['DELETE'])
@jwt_required()
def delete_food_posting(posting_id):
    user_id = get_jwt_identity()
    posting = FoodPosting.query.get_or_404(posting_id)
    
    if posting.publisher_id != user_id:
        return jsonify({'error': '您只能删除自己发布的美食'}), 403
    
    posting.status = 'cancelled'
    db.session.commit()
    
    return jsonify({'message': '美食发布已取消'}), 200


@food_bp.route('/types', methods=['GET'])
@jwt_required()
def get_food_types():
    food_types = [
        {'value': '家常菜', 'label': '家常菜'},
        {'value': '甜点', 'label': '甜点'},
        {'value': '汤品', 'label': '汤品'},
        {'value': '主食', 'label': '主食'},
        {'value': '小吃', 'label': '小吃'},
        {'value': '卤味', 'label': '卤味'},
        {'value': '其他', 'label': '其他'}
    ]
    
    return jsonify(food_types), 200


@food_bp.route('/blind-box-types', methods=['GET'])
@jwt_required()
def get_blind_box_types():
    blind_box_types = [
        {'value': '惊喜餐盒', 'label': '惊喜餐盒'},
        {'value': '素食盲盒', 'label': '素食盲盒'},
        {'value': '肉食盲盒', 'label': '肉食盲盒'},
        {'value': '甜点盲盒', 'label': '甜点盲盒'},
        {'value': '随机组合', 'label': '随机组合'}
    ]
    
    return jsonify(blind_box_types), 200
