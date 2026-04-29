from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Review, ExchangeRequest, User, FoodPosting, FoodSafetyAgreement
from datetime import datetime

review_bp = Blueprint('review', __name__)


@review_bp.route('/', methods=['POST'])
@jwt_required()
def create_review():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    data = request.get_json()
    
    if not data or not data.get('exchange_request_id') or not data.get('rating'):
        return jsonify({'error': '请提供交换请求ID和评分'}), 400
    
    exchange_request = ExchangeRequest.query.get_or_404(data['exchange_request_id'])
    
    if exchange_request.requester_id != user_id:
        return jsonify({'error': '您只能评价自己参与的交换'}), 403
    
    if exchange_request.status != 'completed':
        return jsonify({'error': '只有已完成的交换才能评价'}), 400
    
    existing_review = Review.query.filter_by(exchange_request_id=exchange_request.id).first()
    if existing_review:
        return jsonify({'error': '您已经评价过该交换了'}), 400
    
    rating = data.get('rating')
    if rating < 1 or rating > 5:
        return jsonify({'error': '评分必须在1-5之间'}), 400
    
    food_posting = exchange_request.food_posting
    reviewee_id = food_posting.publisher_id
    
    review = Review(
        exchange_request_id=exchange_request.id,
        food_posting_id=food_posting.id,
        reviewer_id=user_id,
        reviewee_id=reviewee_id,
        rating=rating,
        comment=data.get('comment'),
        images=data.get('images')
    )
    
    db.session.add(review)
    db.session.commit()
    
    return jsonify({
        'message': '评价提交成功',
        'review': review.to_dict()
    }), 201


@review_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_reviews():
    user_id = get_jwt_identity()
    
    reviews = Review.query.filter_by(reviewer_id=user_id).order_by(Review.created_at.desc()).all()
    
    return jsonify([review.to_dict() for review in reviews]), 200


@review_bp.route('/received', methods=['GET'])
@jwt_required()
def get_received_reviews():
    user_id = get_jwt_identity()
    
    reviews = Review.query.filter_by(reviewee_id=user_id).order_by(Review.created_at.desc()).all()
    
    return jsonify([review.to_dict() for review in reviews]), 200


@review_bp.route('/food/<int:food_posting_id>', methods=['GET'])
@jwt_required()
def get_food_reviews(food_posting_id):
    food_posting = FoodPosting.query.get_or_404(food_posting_id)
    
    reviews = Review.query.filter_by(food_posting_id=food_posting_id).order_by(Review.created_at.desc()).all()
    
    return jsonify([review.to_dict() for review in reviews]), 200


@review_bp.route('/user/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user_reviews(user_id):
    user = User.query.get_or_404(user_id)
    
    reviews = Review.query.filter_by(reviewee_id=user_id).order_by(Review.created_at.desc()).all()
    
    review_count = len(reviews)
    avg_rating = 0
    if review_count > 0:
        avg_rating = sum(review.rating for review in reviews) / review_count
    
    return jsonify({
        'user_id': user_id,
        'review_count': review_count,
        'avg_rating': round(avg_rating, 1),
        'reviews': [review.to_dict() for review in reviews]
    }), 200


@review_bp.route('/safety-agreement', methods=['POST'])
@jwt_required()
def sign_safety_agreement():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    data = request.get_json()
    
    agreement_text = '''
    食品安全承诺书
    
    我承诺：
    1. 我发布的所有美食均为家庭自制，使用新鲜、安全的食材。
    2. 我将严格遵守食品卫生规范，确保制作过程清洁卫生。
    3. 我会如实描述美食的成分、制作时间和保存条件。
    4. 如有食品过敏相关问题，我会在发布时明确标注。
    5. 如因我提供的美食导致食品安全问题，我愿意承担相应责任。
    
    签署人：{}
    '''.format(user.real_name or user.username)
    
    existing_active = FoodSafetyAgreement.query.filter_by(
        user_id=user_id,
        is_active=True
    ).first()
    
    if existing_active:
        return jsonify({
            'message': '您已经签署了食品安全承诺书',
            'agreement': existing_active.to_dict()
        }), 200
    
    agreement = FoodSafetyAgreement(
        user_id=user_id,
        agreement_text=agreement_text,
        is_active=True
    )
    
    db.session.add(agreement)
    db.session.commit()
    
    return jsonify({
        'message': '食品安全承诺书签署成功',
        'agreement': agreement.to_dict()
    }), 201


@review_bp.route('/safety-agreement', methods=['GET'])
@jwt_required()
def get_safety_agreement():
    user_id = get_jwt_identity()
    
    agreement = FoodSafetyAgreement.query.filter_by(
        user_id=user_id,
        is_active=True
    ).first()
    
    if not agreement:
        return jsonify({'error': '您还没有签署食品安全承诺书'}), 404
    
    return jsonify(agreement.to_dict()), 200


@review_bp.route('/safety-agreement/check', methods=['GET'])
@jwt_required()
def check_safety_agreement():
    user_id = get_jwt_identity()
    
    agreement = FoodSafetyAgreement.query.filter_by(
        user_id=user_id,
        is_active=True
    ).first()
    
    return jsonify({
        'has_signed': agreement is not None,
        'agreement': agreement.to_dict() if agreement else None
    }), 200
