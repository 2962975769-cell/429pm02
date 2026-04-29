from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import ExchangeRequest, FoodPosting, User, PointsTransaction
from datetime import datetime

exchange_bp = Blueprint('exchange', __name__)


@exchange_bp.route('/', methods=['POST'])
@jwt_required()
def create_exchange_request():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    data = request.get_json()
    
    if not data or not data.get('food_posting_id'):
        return jsonify({'error': '请提供美食发布ID'}), 400
    
    food_posting = FoodPosting.query.get_or_404(data['food_posting_id'])
    
    if food_posting.publisher_id == user_id:
        return jsonify({'error': '不能交换自己发布的美食'}), 400
    
    if food_posting.status != 'active':
        return jsonify({'error': '该美食已不可交换'}), 400
    
    if food_posting.community_id != user.community_id:
        return jsonify({'error': '只能交换所在社区的美食'}), 403
    
    exchange_type = data.get('exchange_type', 'points')
    quantity = data.get('quantity', 1)
    
    if quantity > food_posting.quantity:
        return jsonify({'error': f'剩余数量不足，仅剩 {food_posting.quantity} 份'}), 400
    
    points_used = 0
    gift_description = None
    
    if exchange_type == 'points':
        points_needed = food_posting.price_points * quantity
        if user.points < points_needed:
            return jsonify({'error': f'积分不足，需要 {points_needed} 积分，当前仅有 {user.points} 积分'}), 400
        points_used = points_needed
    elif exchange_type == 'gift':
        gift_description = data.get('gift_description')
        if not gift_description:
            return jsonify({'error': '请描述您要交换的礼物'}), 400
    
    existing_request = ExchangeRequest.query.filter_by(
        food_posting_id=food_posting.id,
        requester_id=user_id,
        status='pending'
    ).first()
    
    if existing_request:
        return jsonify({'error': '您已有待处理的交换请求'}), 400
    
    exchange_request = ExchangeRequest(
        food_posting_id=food_posting.id,
        requester_id=user_id,
        quantity=quantity,
        exchange_type=exchange_type,
        points_used=points_used,
        gift_description=gift_description,
        status='pending'
    )
    
    db.session.add(exchange_request)
    db.session.commit()
    
    return jsonify({
        'message': '交换请求已发送',
        'exchange_request': exchange_request.to_dict()
    }), 201


@exchange_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_exchange_requests():
    user_id = get_jwt_identity()
    status = request.args.get('status')
    
    query = ExchangeRequest.query.filter_by(requester_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    exchange_requests = query.order_by(ExchangeRequest.created_at.desc()).all()
    
    return jsonify([req.to_dict() for req in exchange_requests]), 200


@exchange_bp.route('/received', methods=['GET'])
@jwt_required()
def get_received_exchange_requests():
    user_id = get_jwt_identity()
    status = request.args.get('status')
    
    query = ExchangeRequest.query.join(FoodPosting).filter(
        FoodPosting.publisher_id == user_id
    )
    
    if status:
        query = query.filter(ExchangeRequest.status == status)
    
    exchange_requests = query.order_by(ExchangeRequest.created_at.desc()).all()
    
    return jsonify([req.to_dict() for req in exchange_requests]), 200


@exchange_bp.route('/<int:request_id>/accept', methods=['POST'])
@jwt_required()
def accept_exchange_request(request_id):
    user_id = get_jwt_identity()
    exchange_request = ExchangeRequest.query.get_or_404(request_id)
    food_posting = exchange_request.food_posting
    
    if food_posting.publisher_id != user_id:
        return jsonify({'error': '您不是该美食的发布者'}), 403
    
    if exchange_request.status != 'pending':
        return jsonify({'error': '该请求已被处理'}), 400
    
    if exchange_request.quantity > food_posting.quantity:
        return jsonify({'error': f'剩余数量不足，仅剩 {food_posting.quantity} 份'}), 400
    
    exchange_request.status = 'accepted'
    food_posting.quantity -= exchange_request.quantity
    
    if food_posting.quantity <= 0:
        food_posting.status = 'exchanged'
    
    if exchange_request.exchange_type == 'points':
        requester = exchange_request.requester
        publisher = food_posting.publisher
        
        requester.points -= exchange_request.points_used
        publisher.points += exchange_request.points_used
        
        transaction_requester = PointsTransaction(
            user_id=requester.id,
            exchange_request_id=exchange_request.id,
            amount=-exchange_request.points_used,
            transaction_type='exchange_pay',
            description=f'交换美食：{food_posting.title}'
        )
        
        transaction_publisher = PointsTransaction(
            user_id=publisher.id,
            exchange_request_id=exchange_request.id,
            amount=exchange_request.points_used,
            transaction_type='exchange_receive',
            description=f'收到交换：{food_posting.title}'
        )
        
        db.session.add(transaction_requester)
        db.session.add(transaction_publisher)
    
    db.session.commit()
    
    return jsonify({
        'message': '交换请求已接受',
        'exchange_request': exchange_request.to_dict()
    }), 200


@exchange_bp.route('/<int:request_id>/reject', methods=['POST'])
@jwt_required()
def reject_exchange_request(request_id):
    user_id = get_jwt_identity()
    exchange_request = ExchangeRequest.query.get_or_404(request_id)
    food_posting = exchange_request.food_posting
    
    if food_posting.publisher_id != user_id:
        return jsonify({'error': '您不是该美食的发布者'}), 403
    
    if exchange_request.status != 'pending':
        return jsonify({'error': '该请求已被处理'}), 400
    
    exchange_request.status = 'rejected'
    db.session.commit()
    
    return jsonify({
        'message': '交换请求已拒绝',
        'exchange_request': exchange_request.to_dict()
    }), 200


@exchange_bp.route('/<int:request_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_exchange_request(request_id):
    user_id = get_jwt_identity()
    exchange_request = ExchangeRequest.query.get_or_404(request_id)
    
    if exchange_request.requester_id != user_id:
        return jsonify({'error': '您只能取消自己的交换请求'}), 403
    
    if exchange_request.status != 'pending':
        return jsonify({'error': '该请求已被处理，无法取消'}), 400
    
    exchange_request.status = 'cancelled'
    db.session.commit()
    
    return jsonify({
        'message': '交换请求已取消',
        'exchange_request': exchange_request.to_dict()
    }), 200


@exchange_bp.route('/<int:request_id>/complete', methods=['POST'])
@jwt_required()
def complete_exchange(request_id):
    user_id = get_jwt_identity()
    exchange_request = ExchangeRequest.query.get_or_404(request_id)
    
    if exchange_request.requester_id != user_id and exchange_request.food_posting.publisher_id != user_id:
        return jsonify({'error': '您不是该交换的参与者'}), 403
    
    if exchange_request.status != 'accepted':
        return jsonify({'error': '只有已接受的交换才能完成'}), 400
    
    exchange_request.status = 'completed'
    db.session.commit()
    
    return jsonify({
        'message': '交换已完成',
        'exchange_request': exchange_request.to_dict()
    }), 200


@exchange_bp.route('/types', methods=['GET'])
@jwt_required()
def get_exchange_types():
    exchange_types = [
        {'value': 'points', 'label': '积分交换'},
        {'value': 'gift', 'label': '礼物交换'}
    ]
    
    return jsonify(exchange_types), 200
