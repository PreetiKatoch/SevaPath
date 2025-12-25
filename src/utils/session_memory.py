"""In-memory session management fallback when Redis is unavailable"""
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from src.utils.auth import generate_session_id
from src.config import settings
import logging

logger = logging.getLogger(__name__)

# In-memory session storage (for development when Redis is not available)
_memory_sessions: Dict[str, Dict[str, Any]] = {}
_user_sessions: Dict[str, set] = {}

# Session expiry time
SESSION_EXPIRY_SECONDS = settings.refresh_token_expire_days * 24 * 60 * 60


class MemorySessionManager:
    """Manage user sessions in memory (fallback when Redis unavailable)"""
    
    @staticmethod
    def create_session(user_id: str, user_role: str, refresh_token: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Create a new session in memory"""
        session_id = generate_session_id()
        
        session_data = {
            "user_id": user_id,
            "user_role": user_role,
            "refresh_token": refresh_token,
            "metadata": metadata or {},
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(seconds=SESSION_EXPIRY_SECONDS)
        }
        
        _memory_sessions[session_id] = session_data
        
        # Track user sessions
        if user_id not in _user_sessions:
            _user_sessions[user_id] = set()
        _user_sessions[user_id].add(session_id)
        
        logger.info(f"Session created in memory for user {user_id}")
        return session_id
    
    @staticmethod
    def get_session(session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data from memory"""
        session_data = _memory_sessions.get(session_id)
        
        if session_data is None:
            return None
        
        # Check if expired
        if datetime.utcnow() > session_data["expires_at"]:
            MemorySessionManager.delete_session(session_id)
            return None
        
        # Remove internal fields before returning
        result = session_data.copy()
        result.pop("created_at", None)
        result.pop("expires_at", None)
        
        return result
    
    @staticmethod
    def update_session(session_id: str, data: Dict[str, Any]) -> bool:
        """Update session data in memory"""
        if session_id not in _memory_sessions:
            return False
        
        _memory_sessions[session_id].update(data)
        return True
    
    @staticmethod
    def delete_session(session_id: str) -> None:
        """Delete a session from memory"""
        session_data = _memory_sessions.pop(session_id, None)
        
        if session_data:
            user_id = session_data.get("user_id")
            if user_id and user_id in _user_sessions:
                _user_sessions[user_id].discard(session_id)
                if not _user_sessions[user_id]:
                    _user_sessions.pop(user_id, None)
        
        logger.info(f"Session {session_id} deleted from memory")
    
    @staticmethod
    def invalidate_all_user_sessions(user_id: str) -> None:
        """Invalidate all sessions for a user"""
        session_ids = _user_sessions.get(user_id, set()).copy()
        
        for session_id in session_ids:
            _memory_sessions.pop(session_id, None)
        
        _user_sessions.pop(user_id, None)
        
        logger.info(f"All sessions invalidated for user {user_id}")
    
    @staticmethod
    def refresh_session(session_id: str) -> bool:
        """Refresh session expiry time"""
        if session_id in _memory_sessions:
            _memory_sessions[session_id]["expires_at"] = datetime.utcnow() + timedelta(seconds=SESSION_EXPIRY_SECONDS)
            return True
        return False
    
    @staticmethod
    def cleanup_expired() -> int:
        """Clean up expired sessions (call periodically)"""
        now = datetime.utcnow()
        expired = [
            sid for sid, data in _memory_sessions.items()
            if now > data["expires_at"]
        ]
        
        for session_id in expired:
            MemorySessionManager.delete_session(session_id)
        
        return len(expired)


# Singleton instance
memory_session_manager = MemorySessionManager()
