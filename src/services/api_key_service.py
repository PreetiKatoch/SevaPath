"""Service for API key management"""
from sqlalchemy.orm import Session
from src.models.api_key import APIKey
from src.schemas.api_integration import APIKeyCreate, APIKeyUpdate
from typing import List, Optional, Tuple
from datetime import datetime
import secrets
import hashlib
import uuid


class APIKeyService:
    """Service for managing NGO API keys"""
    
    @staticmethod
    def generate_api_key() -> Tuple[str, str, str]:
        """Generate a new API key
        
        Returns:
            Tuple of (full_key, key_hash, key_prefix)
        """
        # Generate a secure random key
        key = f"ngo_{secrets.token_urlsafe(32)}"
        
        # Hash the key for storage
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        
        # Store first 8 characters as prefix for identification
        key_prefix = key[:12]
        
        return key, key_hash, key_prefix
    
    @staticmethod
    def hash_api_key(key: str) -> str:
        """Hash an API key for comparison
        
        Args:
            key: API key to hash
            
        Returns:
            SHA256 hash of the key
        """
        return hashlib.sha256(key.encode()).hexdigest()
    
    @staticmethod
    def create_api_key(
        db: Session,
        ngo_id: str,
        key_data: APIKeyCreate
    ) -> Tuple[APIKey, str]:
        """Create a new API key for an NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            key_data: API key creation data
            
        Returns:
            Tuple of (APIKey instance, full API key)
        """
        # Generate API key
        full_key, key_hash, key_prefix = APIKeyService.generate_api_key()
        
        # Create API key record
        api_key = APIKey(
            id=str(uuid.uuid4()),
            ngo_id=ngo_id,
            key_hash=key_hash,
            key_prefix=key_prefix,
            name=key_data.name,
            description=key_data.description,
            rate_limit_per_minute=key_data.rate_limit_per_minute,
            rate_limit_per_hour=key_data.rate_limit_per_hour,
            expires_at=key_data.expires_at,
            is_active=True
        )
        
        db.add(api_key)
        db.commit()
        db.refresh(api_key)
        
        return api_key, full_key
    
    @staticmethod
    def get_api_key_by_id(db: Session, key_id: str, ngo_id: str) -> Optional[APIKey]:
        """Get an API key by ID
        
        Args:
            db: Database session
            key_id: API key ID
            ngo_id: NGO ID (for authorization)
            
        Returns:
            APIKey instance or None
        """
        return db.query(APIKey).filter(
            APIKey.id == key_id,
            APIKey.ngo_id == ngo_id
        ).first()
    
    @staticmethod
    def get_api_keys_by_ngo(db: Session, ngo_id: str) -> List[APIKey]:
        """Get all API keys for an NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            
        Returns:
            List of APIKey instances
        """
        return db.query(APIKey).filter(APIKey.ngo_id == ngo_id).all()
    
    @staticmethod
    def verify_api_key(db: Session, key: str) -> Optional[APIKey]:
        """Verify an API key and return the associated record
        
        Args:
            db: Database session
            key: API key to verify
            
        Returns:
            APIKey instance if valid, None otherwise
        """
        key_hash = APIKeyService.hash_api_key(key)
        
        api_key = db.query(APIKey).filter(APIKey.key_hash == key_hash).first()
        
        if api_key and api_key.is_valid():
            # Update last used timestamp and request count
            api_key.last_used_at = datetime.utcnow()
            api_key.total_requests += 1
            db.commit()
            return api_key
        
        return None
    
    @staticmethod
    def update_api_key(
        db: Session,
        key_id: str,
        ngo_id: str,
        update_data: APIKeyUpdate
    ) -> Optional[APIKey]:
        """Update an API key
        
        Args:
            db: Database session
            key_id: API key ID
            ngo_id: NGO ID (for authorization)
            update_data: Update data
            
        Returns:
            Updated APIKey instance or None
        """
        api_key = APIKeyService.get_api_key_by_id(db, key_id, ngo_id)
        
        if not api_key:
            return None
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(api_key, field, value)
        
        db.commit()
        db.refresh(api_key)
        
        return api_key
    
    @staticmethod
    def delete_api_key(db: Session, key_id: str, ngo_id: str) -> bool:
        """Delete an API key
        
        Args:
            db: Database session
            key_id: API key ID
            ngo_id: NGO ID (for authorization)
            
        Returns:
            True if deleted, False if not found
        """
        api_key = APIKeyService.get_api_key_by_id(db, key_id, ngo_id)
        
        if not api_key:
            return False
        
        db.delete(api_key)
        db.commit()
        
        return True
    
    @staticmethod
    def revoke_api_key(db: Session, key_id: str, ngo_id: str) -> Optional[APIKey]:
        """Revoke (deactivate) an API key
        
        Args:
            db: Database session
            key_id: API key ID
            ngo_id: NGO ID (for authorization)
            
        Returns:
            Updated APIKey instance or None
        """
        api_key = APIKeyService.get_api_key_by_id(db, key_id, ngo_id)
        
        if not api_key:
            return None
        
        api_key.is_active = False
        db.commit()
        db.refresh(api_key)
        
        return api_key
