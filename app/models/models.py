from datetime import datetime
from app import db


class Community(db.Model):
    __tablename__ = 'community'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    address = db.Column(db.String(200), nullable=False)
    latitude = db.Column(db.Float, nullable=False, index=True)
    longitude = db.Column(db.Float, nullable=False, index=True)
    radius = db.Column(db.Float, default=0.5)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    users = db.relationship(
        'User', 
        backref='community', 
        lazy='dynamic',
        passive_deletes=True
    )
    food_postings = db.relationship(
        'FoodPosting', 
        backref='community', 
        lazy='dynamic',
        passive_deletes=True
    )


class User(db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar = db.Column(db.String(200))
    community_id = db.Column(
        db.Integer, 
        db.ForeignKey('community.id', ondelete='SET NULL'),
        index=True,
        nullable=True
    )
    points = db.Column(db.Integer, default=100)
    is_verified = db.Column(db.Boolean, default=False)
    is_food_chef = db.Column(db.Boolean, default=False, index=True)
    bio = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    profile = db.relationship(
        'UserProfile', 
        backref='user', 
        uselist=False,
        lazy=True,
        passive_deletes=True
    )
    food_postings = db.relationship(
        'FoodPosting', 
        backref='publisher', 
        lazy='dynamic',
        foreign_keys='FoodPosting.publisher_id',
        passive_deletes=True
    )
    exchange_requests = db.relationship(
        'ExchangeRequest', 
        backref='requester', 
        lazy='dynamic',
        foreign_keys='ExchangeRequest.requester_id',
        passive_deletes=True
    )
    reviews_given = db.relationship(
        'Review', 
        backref='reviewer', 
        lazy='dynamic',
        foreign_keys='Review.reviewer_id',
        passive_deletes=True
    )
    reviews_received = db.relationship(
        'Review', 
        backref='reviewee', 
        lazy='dynamic',
        foreign_keys='Review.reviewee_id',
        passive_deletes=True
    )
    points_transactions = db.relationship(
        'PointsTransaction', 
        backref='user', 
        lazy='dynamic',
        passive_deletes=True
    )
    safety_agreements = db.relationship(
        'FoodSafetyAgreement', 
        backref='user', 
        lazy='dynamic',
        passive_deletes=True
    )


class UserProfile(db.Model):
    __tablename__ = 'user_profile'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, 
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        unique=True,
        index=True
    )
    encrypted_real_name = db.Column(db.Text, nullable=True)
    encrypted_phone = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class FoodSafetyAgreement(db.Model):
    __tablename__ = 'food_safety_agreement'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, 
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    agreement_text = db.Column(db.Text, nullable=False)
    signed_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True, index=True)
    expires_at = db.Column(db.DateTime)


class FoodPosting(db.Model):
    __tablename__ = 'food_posting'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    food_type = db.Column(db.String(50), nullable=False, index=True)
    quantity = db.Column(db.Integer, nullable=False)
    unit = db.Column(db.String(20), default='份')
    images = db.Column(db.JSON)
    publisher_id = db.Column(
        db.Integer, 
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    community_id = db.Column(
        db.Integer, 
        db.ForeignKey('community.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    price_points = db.Column(db.Integer, default=0)
    is_blind_box = db.Column(db.Boolean, default=False, index=True)
    blind_box_type = db.Column(db.String(50), index=True)
    status = db.Column(db.String(20), default='active', index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = db.Column(db.DateTime, index=True)
    
    exchange_requests = db.relationship(
        'ExchangeRequest', 
        backref='food_posting', 
        lazy='dynamic',
        passive_deletes=True
    )
    reviews = db.relationship(
        'Review', 
        backref='food_posting', 
        lazy='dynamic',
        passive_deletes=True
    )


class ExchangeRequest(db.Model):
    __tablename__ = 'exchange_request'
    
    id = db.Column(db.Integer, primary_key=True)
    food_posting_id = db.Column(
        db.Integer, 
        db.ForeignKey('food_posting.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    requester_id = db.Column(
        db.Integer, 
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    quantity = db.Column(db.Integer, default=1)
    exchange_type = db.Column(db.String(20), nullable=False, index=True)
    points_used = db.Column(db.Integer, default=0)
    gift_description = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending', index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    review = db.relationship(
        'Review', 
        backref='exchange_request', 
        uselist=False,
        lazy=True,
        passive_deletes=True
    )
    points_transaction = db.relationship(
        'PointsTransaction', 
        backref='exchange_request', 
        uselist=False,
        lazy=True,
        passive_deletes=True
    )


class Review(db.Model):
    __tablename__ = 'review'
    
    id = db.Column(db.Integer, primary_key=True)
    exchange_request_id = db.Column(
        db.Integer, 
        db.ForeignKey('exchange_request.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    food_posting_id = db.Column(
        db.Integer, 
        db.ForeignKey('food_posting.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    reviewer_id = db.Column(
        db.Integer, 
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    reviewee_id = db.Column(
        db.Integer, 
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    images = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)


class PointsTransaction(db.Model):
    __tablename__ = 'points_transaction'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, 
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    exchange_request_id = db.Column(
        db.Integer, 
        db.ForeignKey('exchange_request.id', ondelete='SET NULL'),
        nullable=True,
        index=True
    )
    amount = db.Column(db.Integer, nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False, index=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
