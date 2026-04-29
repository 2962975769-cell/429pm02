import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend


class AESEncryption:
    NONCE_LENGTH = 12
    SALT_LENGTH = 16
    KEY_LENGTH = 32
    ITERATIONS = 100000
    
    def __init__(self, secret_key: str = None):
        self._base_key = self._get_secret_key(secret_key)
    
    def _get_secret_key(self, secret_key: str = None) -> bytes:
        if secret_key:
            key = secret_key.encode('utf-8')
        else:
            from flask import current_app
            key = current_app.config.get('SECRET_KEY', 'default-secret-key').encode('utf-8')
        
        if len(key) < self.KEY_LENGTH:
            key = key.ljust(self.KEY_LENGTH, b'\x00')
        elif len(key) > self.KEY_LENGTH:
            key = key[:self.KEY_LENGTH]
        
        return key
    
    def _derive_key(self, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.KEY_LENGTH,
            salt=salt,
            iterations=self.ITERATIONS,
            backend=default_backend()
        )
        return kdf.derive(self._base_key)
    
    def encrypt(self, plaintext: str) -> str:
        if plaintext is None:
            return None
        
        salt = os.urandom(self.SALT_LENGTH)
        nonce = os.urandom(self.NONCE_LENGTH)
        
        derived_key = self._derive_key(salt)
        aesgcm = AESGCM(derived_key)
        
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode('utf-8'), None)
        
        combined = salt + nonce + ciphertext
        return base64.b64encode(combined).decode('utf-8')
    
    def decrypt(self, ciphertext_str: str) -> str:
        if ciphertext_str is None:
            return None
        
        try:
            combined = base64.b64decode(ciphertext_str)
            
            salt = combined[:self.SALT_LENGTH]
            nonce = combined[self.SALT_LENGTH:self.SALT_LENGTH + self.NONCE_LENGTH]
            ciphertext = combined[self.SALT_LENGTH + self.NONCE_LENGTH:]
            
            derived_key = self._derive_key(salt)
            aesgcm = AESGCM(derived_key)
            
            plaintext = aesgcm.decrypt(nonce, ciphertext, None)
            return plaintext.decode('utf-8')
        
        except Exception:
            return None


aes_encryption = AESEncryption()


def encrypt_field(value: str) -> str:
    return aes_encryption.encrypt(value)


def decrypt_field(value: str) -> str:
    return aes_encryption.decrypt(value)
