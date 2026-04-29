from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Community, User
import math

community_bp = Blueprint('community', __name__)


def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371.0
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance


@community_bp.route('/', methods=['GET'])
@jwt_required()
def get_communities():
    communities = Community.query.all()
    return jsonify([community.to_dict() for community in communities]), 200


@community_bp.route('/nearby', methods=['GET'])
@jwt_required()
def get_nearby_communities():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    latitude = request.args.get('latitude', type=float)
    longitude = request.args.get('longitude', type=float)
    radius = request.args.get('radius', default=5.0, type=float)
    
    if not latitude or not longitude:
        return jsonify({'error': '请提供经纬度参数'}), 400
    
    communities = Community.query.all()
    nearby_communities = []
    
    for community in communities:
        distance = calculate_distance(
            latitude, longitude,
            community.latitude, community.longitude
        )
        if distance <= radius:
            community_dict = community.to_dict()
            community_dict['distance_km'] = round(distance, 2)
            nearby_communities.append(community_dict)
    
    nearby_communities.sort(key=lambda x: x['distance_km'])
    
    return jsonify(nearby_communities), 200


@community_bp.route('/<int:community_id>', methods=['GET'])
@jwt_required()
def get_community(community_id):
    community = Community.query.get_or_404(community_id)
    return jsonify(community.to_dict()), 200


@community_bp.route('/', methods=['POST'])
@jwt_required()
def create_community():
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('address') or not data.get('latitude') or not data.get('longitude'):
        return jsonify({'error': '请提供社区名称、地址和经纬度'}), 400
    
    community = Community(
        name=data['name'],
        address=data['address'],
        latitude=data['latitude'],
        longitude=data['longitude'],
        radius=data.get('radius', 0.5)
    )
    
    db.session.add(community)
    db.session.commit()
    
    return jsonify({
        'message': '社区创建成功',
        'community': community.to_dict()
    }), 201


@community_bp.route('/join/<int:community_id>', methods=['POST'])
@jwt_required()
def join_community(community_id):
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    community = Community.query.get_or_404(community_id)
    
    if user.community_id == community_id:
        return jsonify({'error': '您已经是该社区的成员了'}), 400
    
    user.community_id = community_id
    db.session.commit()
    
    return jsonify({
        'message': f'成功加入社区：{community.name}',
        'user': user.to_dict(include_sensitive=True)
    }), 200


@community_bp.route('/members', methods=['GET'])
@jwt_required()
def get_community_members():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    if not user.community_id:
        return jsonify({'error': '您还没有加入任何社区'}), 400
    
    members = User.query.filter_by(community_id=user.community_id).all()
    
    return jsonify([member.to_dict() for member in members]), 200


@community_bp.route('/food-chefs', methods=['GET'])
@jwt_required()
def get_community_chefs():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    
    if not user.community_id:
        return jsonify({'error': '您还没有加入任何社区'}), 400
    
    chefs = User.query.filter_by(
        community_id=user.community_id,
        is_food_chef=True
    ).all()
    
    return jsonify([chef.to_dict() for chef in chefs]), 200
