"""Base model with common fields and encryption utilities"""
from datetime import datetime
from sqlalchemy import Column, DateTime
from sqlalchemy.ext.declarative import declared_attr
from cryptography.fernet import Fernet
from src.config import settings
import base64


class TimestampMixin:
    """Mixin to add created_at and updated_at timestamps"""
    
    @declared_attr
    def created_at(cls):
        return Column(DateTime, default=datetime.utcnow, nullable=False)
    
    @declared_attr
    def updated_at(cls):
        return Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class EncryptionHelper:
    """Helper class for field-level encryption of PII data"""
    
    def __init__(self):
        # Ensure the encryption key is properly formatted for Fernet
        key = settings.encryption_key.encode() if isinstance(settings.encryption_key, str) else settings.encryption_key
        # Fernet requires a 32-byte base64-encoded key
        if len(key) != 44:  # Base64 encoded 32 bytes = 44 characters
            # Pad or hash the key to make it 32 bytes, then base64 encode
            from hashlib import sha256
            hashed = sha256(key).digest()
            key = base64.urlsafe_b64encode(hashed)
        self.cipher = Fernet(key)
    
    def encrypt(self, value: str) -> str:
        """Encrypt a string value"""
        if not value:
            return value
        encrypted = self.cipher.encrypt(value.encode())
        return encrypted.decode()
    
    def decrypt(self, encrypted_value: str) -> str:
        """Decrypt an encrypted string value"""
        if not encrypted_value:
            return encrypted_value
        decrypted = self.cipher.decrypt(encrypted_value.encode())
        return decrypted.decode()


# Global encryption helper instance
encryption_helper = EncryptionHelper()
