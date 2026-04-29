from werkzeug.security import generate_password_hash, check_password_hash
from typing import Optional


class AuthService:
    
    @staticmethod
    def hash_password(password: str) -> str:
        return generate_password_hash(password)
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        return check_password_hash(password_hash, password)
    
    @staticmethod
    def validate_password_strength(password: str) -> tuple[bool, str]:
        if len(password) < 8:
            return False, "密码长度至少为8位"
        if not any(c.isupper() for c in password):
            return False, "密码需要包含至少一个大写字母"
        if not any(c.islower() for c in password):
            return False, "密码需要包含至少一个小写字母"
        if not any(c.isdigit() for c in password):
            return False, "密码需要包含至少一个数字"
        return True, "密码强度符合要求"


auth_service = AuthService()
