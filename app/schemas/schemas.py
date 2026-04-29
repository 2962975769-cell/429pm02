from datetime import datetime
from marshmallow import Schema, fields, validate, validates, ValidationError, pre_load, post_dump
from app.utils.encryption import decrypt_field


class CommunitySchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    address = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    latitude = fields.Float(required=True)
    longitude = fields.Float(required=True)
    radius = fields.Float(missing=0.5)
    created_at = fields.DateTime(dump_only=True, format='iso')
    
    @validates('latitude')
    def validate_latitude(self, value):
        if not (-90 <= value <= 90):
            raise ValidationError('纬度必须在 -90 到 90 之间')
    
    @validates('longitude')
    def validate_longitude(self, value):
        if not (-180 <= value <= 180):
            raise ValidationError('经度必须在 -180 到 180 之间')
    
    class Meta:
        ordered = True


class UserProfileSchema(Schema):
    real_name = fields.Str(allow_none=True, validate=validate.Length(max=50))
    phone = fields.Str(allow_none=True, validate=validate.Length(max=20))
    created_at = fields.DateTime(dump_only=True, format='iso')
    updated_at = fields.DateTime(dump_only=True, format='iso')


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(
        required=True, 
        validate=validate.Length(min=3, max=80),
        error_messages={'required': '用户名不能为空'}
    )
    email = fields.Email(
        required=True,
        error_messages={'required': '邮箱不能为空', 'invalid': '邮箱格式不正确'}
    )
    password = fields.Str(
        load_only=True,
        required=True,
        validate=validate.Length(min=8),
        error_messages={'required': '密码不能为空'}
    )
    avatar = fields.Str(allow_none=True, validate=validate.Length(max=200))
    community_id = fields.Int(allow_none=True)
    points = fields.Int(dump_only=True)
    is_verified = fields.Bool(dump_only=True)
    is_food_chef = fields.Bool(dump_only=True)
    bio = fields.Str(allow_none=True)
    created_at = fields.DateTime(dump_only=True, format='iso')
    updated_at = fields.DateTime(dump_only=True, format='iso')
    
    real_name = fields.Method('get_real_name', dump_only=True)
    phone = fields.Method('get_phone', dump_only=True)
    profile = fields.Nested(UserProfileSchema, load_only=True, allow_none=True)
    
    def get_real_name(self, obj):
        if hasattr(obj, 'profile') and obj.profile and obj.profile.encrypted_real_name:
            return decrypt_field(obj.profile.encrypted_real_name)
        return None
    
    def get_phone(self, obj):
        if hasattr(obj, 'profile') and obj.profile and obj.profile.encrypted_phone:
            return decrypt_field(obj.profile.encrypted_phone)
        return None
    
    class Meta:
        ordered = True


class UserLoginSchema(Schema):
    email = fields.Email(
        required=True,
        error_messages={'required': '邮箱不能为空', 'invalid': '邮箱格式不正确'}
    )
    password = fields.Str(
        required=True,
        error_messages={'required': '密码不能为空'}
    )
    
    class Meta:
        ordered = True


class UserUpdateSchema(Schema):
    avatar = fields.Str(allow_none=True, validate=validate.Length(max=200))
    bio = fields.Str(allow_none=True)
    community_id = fields.Int(allow_none=True)
    real_name = fields.Str(allow_none=True, validate=validate.Length(max=50))
    phone = fields.Str(allow_none=True, validate=validate.Length(max=20))
    
    class Meta:
        ordered = True


class FoodSafetyAgreementSchema(Schema):
    id = fields.Int(dump_only=True)
    user_id = fields.Int(dump_only=True)
    agreement_text = fields.Str(dump_only=True)
    signed_at = fields.DateTime(dump_only=True, format='iso')
    is_active = fields.Bool(dump_only=True)
    expires_at = fields.DateTime(dump_only=True, format='iso', allow_none=True)
    
    class Meta:
        ordered = True


class FoodPostingSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=100),
        error_messages={'required': '标题不能为空'}
    )
    description = fields.Str(
        required=True,
        validate=validate.Length(min=1),
        error_messages={'required': '描述不能为空'}
    )
    food_type = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50),
        error_messages={'required': '美食类型不能为空'}
    )
    quantity = fields.Int(
        required=True,
        validate=validate.Range(min=1),
        error_messages={'required': '数量不能为空', 'min': '数量必须至少为1'}
    )
    unit = fields.Str(missing='份', validate=validate.Length(max=20))
    images = fields.List(fields.Str(), allow_none=True)
    publisher_id = fields.Int(dump_only=True)
    community_id = fields.Int(dump_only=True)
    price_points = fields.Int(missing=0, validate=validate.Range(min=0))
    is_blind_box = fields.Bool(missing=False)
    blind_box_type = fields.Str(allow_none=True, validate=validate.Length(max=50))
    status = fields.Str(dump_only=True)
    created_at = fields.DateTime(dump_only=True, format='iso')
    updated_at = fields.DateTime(dump_only=True, format='iso')
    expires_at = fields.DateTime(dump_only=True, format='iso', allow_none=True)
    
    expires_hours = fields.Int(load_only=True, missing=24, validate=validate.Range(min=1, max=168))
    
    @validates('blind_box_type')
    def validate_blind_box_type(self, value):
        valid_types = ['惊喜餐盒', '素食盲盒', '肉食盲盒', '甜点盲盒', '随机组合']
        if value and value not in valid_types:
            raise ValidationError(f'盲盒类型必须是: {", ".join(valid_types)}')
    
    class Meta:
        ordered = True


class FoodPostingUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=100))
    description = fields.Str(validate=validate.Length(min=1))
    quantity = fields.Int(validate=validate.Range(min=0))
    unit = fields.Str(validate=validate.Length(max=20))
    images = fields.List(fields.Str(), allow_none=True)
    price_points = fields.Int(validate=validate.Range(min=0))
    
    class Meta:
        ordered = True


class ExchangeRequestSchema(Schema):
    id = fields.Int(dump_only=True)
    food_posting_id = fields.Int(
        required=True,
        error_messages={'required': '美食发布ID不能为空'}
    )
    requester_id = fields.Int(dump_only=True)
    quantity = fields.Int(missing=1, validate=validate.Range(min=1))
    exchange_type = fields.Str(
        required=True,
        validate=validate.OneOf(['points', 'gift']),
        error_messages={'required': '交换类型不能为空', 'oneOf': '交换类型必须是 points 或 gift'}
    )
    points_used = fields.Int(dump_only=True)
    gift_description = fields.Str(allow_none=True)
    status = fields.Str(dump_only=True)
    created_at = fields.DateTime(dump_only=True, format='iso')
    updated_at = fields.DateTime(dump_only=True, format='iso')
    
    @pre_load
    def validate_gift_description(self, data, **kwargs):
        exchange_type = data.get('exchange_type')
        if exchange_type == 'gift' and not data.get('gift_description'):
            raise ValidationError('礼物交换需要提供礼物描述')
        return data
    
    class Meta:
        ordered = True


class ReviewSchema(Schema):
    id = fields.Int(dump_only=True)
    exchange_request_id = fields.Int(
        required=True,
        error_messages={'required': '交换请求ID不能为空'}
    )
    food_posting_id = fields.Int(dump_only=True)
    reviewer_id = fields.Int(dump_only=True)
    reviewee_id = fields.Int(dump_only=True)
    rating = fields.Int(
        required=True,
        validate=validate.Range(min=1, max=5),
        error_messages={'required': '评分不能为空', 'min': '评分最低为1', 'max': '评分最高为5'}
    )
    comment = fields.Str(allow_none=True)
    images = fields.List(fields.Str(), allow_none=True)
    created_at = fields.DateTime(dump_only=True, format='iso')
    
    class Meta:
        ordered = True


class PointsTransactionSchema(Schema):
    id = fields.Int(dump_only=True)
    user_id = fields.Int(dump_only=True)
    exchange_request_id = fields.Int(dump_only=True, allow_none=True)
    amount = fields.Int(dump_only=True)
    transaction_type = fields.Str(dump_only=True)
    description = fields.Str(dump_only=True, allow_none=True)
    created_at = fields.DateTime(dump_only=True, format='iso')
    
    class Meta:
        ordered = True


community_schema = CommunitySchema()
communities_schema = CommunitySchema(many=True)

user_schema = UserSchema()
users_schema = UserSchema(many=True, exclude=('email', 'phone', 'real_name'))
user_login_schema = UserLoginSchema()
user_update_schema = UserUpdateSchema()

food_safety_agreement_schema = FoodSafetyAgreementSchema()

food_posting_schema = FoodPostingSchema()
food_postings_schema = FoodPostingSchema(many=True)
food_posting_update_schema = FoodPostingUpdateSchema()

exchange_request_schema = ExchangeRequestSchema()
exchange_requests_schema = ExchangeRequestSchema(many=True)

review_schema = ReviewSchema()
reviews_schema = ReviewSchema(many=True)

points_transaction_schema = PointsTransactionSchema()
points_transactions_schema = PointsTransactionSchema(many=True)
