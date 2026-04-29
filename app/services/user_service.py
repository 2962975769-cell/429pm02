from typing import Optional, Dict, Any
from app import db
from app.models import User, UserProfile, Community
from app.utils.encryption import encrypt_field, decrypt_field
from app.services.auth_service import auth_service


class UserService:
    
    @staticmethod
    def create_user(username: str, email: str, password: str, **kwargs) -> User:
        password_hash = auth_service.hash_password(password)
        
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            community_id=kwargs.get('community_id'),
            is_verified=kwargs.get('is_verified', False),
            is_food_chef=kwargs.get('is_food_chef', False),
            bio=kwargs.get('bio')
        )
        
        db.session.add(user)
        db.session.flush()
        
        real_name = kwargs.get('real_name')
        phone = kwargs.get('phone')
        
        if real_name or phone:
            profile = UserProfile(
                user_id=user.id,
                encrypted_real_name=encrypt_field(real_name) if real_name else None,
                encrypted_phone=encrypt_field(phone) if phone else None
            )
            db.session.add(profile)
        
        db.session.commit()
        return user
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        return User.query.get(user_id)
    
    @staticmethod
    def get_user_by_email(email: str) -> Optional[User]:
        return User.query.filter_by(email=email).first()
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[User]:
        return User.query.filter_by(username=username).first()
    
    @staticmethod
    def get_user_profile(user_id: int) -> Optional[UserProfile]:
        return UserProfile.query.filter_by(user_id=user_id).first()
    
    @staticmethod
    def update_user_profile(user_id: int, **kwargs) -> Optional[UserProfile]:
        profile = UserService.get_user_profile(user_id)
        
        if not profile:
            profile = UserProfile(user_id=user_id)
            db.session.add(profile)
        
        if 'real_name' in kwargs:
            real_name = kwargs.get('real_name')
            profile.encrypted_real_name = encrypt_field(real_name) if real_name else None
        
        if 'phone' in kwargs:
            phone = kwargs.get('phone')
            profile.encrypted_phone = encrypt_field(phone) if phone else None
        
        db.session.commit()
        return profile
    
    @staticmethod
    def get_user_with_profile(user_id: int) -> Dict[str, Any]:
        user = UserService.get_user_by_id(user_id)
        if not user:
            return None
        
        profile = UserService.get_user_profile(user_id)
        
        user_data = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'avatar': user.avatar,
            'community_id': user.community_id,
            'points': user.points,
            'is_verified': user.is_verified,
            'is_food_chef': user.is_food_chef,
            'bio': user.bio,
            'created_at': user.created_at.isoformat() if user.created_at else None,
            'updated_at': user.updated_at.isoformat() if user.updated_at else None,
            'real_name': None,
            'phone': None
        }
        
        if profile:
            user_data['real_name'] = decrypt_field(profile.encrypted_real_name)
            user_data['phone'] = decrypt_field(profile.encrypted_phone)
        
        return user_data
    
    @staticmethod
    def update_user_basic(user_id: int, **kwargs) -> Optional[User]:
        user = UserService.get_user_by_id(user_id)
        if not user:
            return None
        
        if 'avatar' in kwargs:
            user.avatar = kwargs.get('avatar')
        if 'bio' in kwargs:
            user.bio = kwargs.get('bio')
        if 'community_id' in kwargs:
            user.community_id = kwargs.get('community_id')
        
        db.session.commit()
        return user
    
    @staticmethod
    def become_chef(user_id: int) -> bool:
        user = UserService.get_user_by_id(user_id)
        if not user or user.is_food_chef:
            return False
        
        user.is_food_chef = True
        db.session.commit()
        return True
    
    @staticmethod
    def verify_password(user_id: int, password: str) -> bool:
        user = UserService.get_user_by_id(user_id)
        if not user:
            return False
        return auth_service.verify_password(password, user.password_hash)
    
    @staticmethod
    def change_password(user_id: int, old_password: str, new_password: str) -> tuple[bool, str]:
        user = UserService.get_user_by_id(user_id)
        if not user:
            return False, "用户不存在"
        
        if not auth_service.verify_password(old_password, user.password_hash):
            return False, "原密码错误"
        
        is_valid, msg = auth_service.validate_password_strength(new_password)
        if not is_valid:
            return False, msg
        
        user.password_hash = auth_service.hash_password(new_password)
        db.session.commit()
        return True, "密码修改成功"


user_service = UserService()
