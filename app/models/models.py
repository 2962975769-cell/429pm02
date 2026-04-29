from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash


class Community(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    radius = db.Column(db.Float, default=0.5)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    users = db.relationship('User', backref='community', lazy=True)
    food_postings = db.relationship('FoodPosting', backref='community', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'radius': self.radius,
            'created_at': self.created_at.isoformat()
        }


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    real_name = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    avatar = db.Column(db.String(200))
    community_id = db.Column(db.Integer, db.ForeignKey('community.id'))
    points = db.Column(db.Integer, default=100)
    is_verified = db.Column(db.Boolean, default=False)
    is_food_chef = db.Column(db.Boolean, default=False)
    bio = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    food_postings = db.relationship('FoodPosting', backref='publisher', lazy=True)
    exchange_requests = db.relationship('ExchangeRequest', backref='requester', lazy=True)
    reviews_given = db.relationship('Review', foreign_keys='Review.reviewer_id', backref='reviewer', lazy=True)
    reviews_received = db.relationship('Review', foreign_keys='Review.reviewee_id', backref='reviewee', lazy=True)
    points_transactions = db.relationship('PointsTransaction', backref='user', lazy=True)
    safety_agreements = db.relationship('FoodSafetyAgreement', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self, include_sensitive=False):
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'real_name': self.real_name,
            'phone': self.phone,
            'avatar': self.avatar,
            'community_id': self.community_id,
            'points': self.points,
            'is_verified': self.is_verified,
            'is_food_chef': self.is_food_chef,
            'bio': self.bio,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        if include_sensitive:
            data['email'] = self.email
            data['phone'] = self.phone
        return data


class FoodSafetyAgreement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    agreement_text = db.Column(db.Text, nullable=False)
    signed_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    expires_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'agreement_text': self.agreement_text,
            'signed_at': self.signed_at.isoformat(),
            'is_active': self.is_active,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
        }


class FoodPosting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    food_type = db.Column(db.String(50), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit = db.Column(db.String(20), default='份')
    images = db.Column(db.JSON)
    publisher_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    community_id = db.Column(db.Integer, db.ForeignKey('community.id'), nullable=False)
    price_points = db.Column(db.Integer, default=0)
    is_blind_box = db.Column(db.Boolean, default=False)
    blind_box_type = db.Column(db.String(50))
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    
    exchange_requests = db.relationship('ExchangeRequest', backref='food_posting', lazy=True)
    reviews = db.relationship('Review', backref='food_posting', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'food_type': self.food_type,
            'quantity': self.quantity,
            'unit': self.unit,
            'images': self.images,
            'publisher_id': self.publisher_id,
            'community_id': self.community_id,
            'price_points': self.price_points,
            'is_blind_box': self.is_blind_box,
            'blind_box_type': self.blind_box_type,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
        }


class ExchangeRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    food_posting_id = db.Column(db.Integer, db.ForeignKey('food_posting.id'), nullable=False)
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    exchange_type = db.Column(db.String(20), nullable=False)
    points_used = db.Column(db.Integer, default=0)
    gift_description = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    review = db.relationship('Review', backref='exchange_request', uselist=False, lazy=True)
    points_transaction = db.relationship('PointsTransaction', backref='exchange_request', uselist=False, lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'food_posting_id': self.food_posting_id,
            'requester_id': self.requester_id,
            'quantity': self.quantity,
            'exchange_type': self.exchange_type,
            'points_used': self.points_used,
            'gift_description': self.gift_description,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exchange_request_id = db.Column(db.Integer, db.ForeignKey('exchange_request.id'), nullable=False)
    food_posting_id = db.Column(db.Integer, db.ForeignKey('food_posting.id'), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    reviewee_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    images = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'exchange_request_id': self.exchange_request_id,
            'food_posting_id': self.food_posting_id,
            'reviewer_id': self.reviewer_id,
            'reviewee_id': self.reviewee_id,
            'rating': self.rating,
            'comment': self.comment,
            'images': self.images,
            'created_at': self.created_at.isoformat()
        }


class PointsTransaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    exchange_request_id = db.Column(db.Integer, db.ForeignKey('exchange_request.id'))
    amount = db.Column(db.Integer, nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'exchange_request_id': self.exchange_request_id,
            'amount': self.amount,
            'transaction_type': self.transaction_type,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }
