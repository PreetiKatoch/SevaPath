"""Redis client configuration for caching and session management"""
import redis
import json
from typing import Optional, Any, Iterator
from src.config import settings


class RedisClient:
    """Redis client wrapper for caching and session management"""
    
    def __init__(self):
        self._cache_client: Optional[redis.Redis] = None
        self._session_client: Optional[redis.Redis] = None
    
    @property
    def cache(self) -> redis.Redis:
        """Get Redis client for caching (DB 0)"""
        if self._cache_client is None:
            self._cache_client = redis.from_url(
                settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=1,  # Reduced from 5 to 1 second
                socket_timeout=1,  # Added socket timeout
                socket_keepalive=True,
            )
        return self._cache_client
    
    @property
    def session(self) -> redis.Redis:
        """Get Redis client for session management (DB 1)"""
        if self._session_client is None:
            # Parse URL and modify DB number
            url_parts = settings.redis_url.rsplit('/', 1)
            session_url = f"{url_parts[0]}/{settings.redis_session_db}"
            
            self._session_client = redis.from_url(
                session_url,
                decode_responses=True,
                socket_connect_timeout=1,  # Reduced from 5 to 1 second
                socket_timeout=1,  # Added socket timeout
                socket_keepalive=True,
            )
        return self._session_client
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache, deserializing JSON if needed"""
        try:
            value = self.cache.get(key)
            if value:
                try:
                    return json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    return value
            return None
        except Exception:
            return None
    
    def setex(self, key: str, seconds: int, value: Any) -> bool:
        """Set value with expiration, serializing to JSON if needed"""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            self.cache.setex(key, seconds, value)
            return True
        except Exception:
            return False
    
    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        try:
            self.cache.delete(key)
            return True
        except Exception:
            return False
    
    def scan_iter(self, match: str = "*", count: int = 100) -> Iterator[str]:
        """Scan keys matching pattern"""
        try:
            return self.cache.scan_iter(match=match, count=count)
        except Exception:
            return iter([])
    
    def close(self):
        """Close Redis connections"""
        if self._cache_client:
            self._cache_client.close()
        if self._session_client:
            self._session_client.close()
    
    def ping(self) -> bool:
        """Check if Redis is accessible"""
        try:
            return self.cache.ping() and self.session.ping()
        except Exception:
            return False
    
    def sadd(self, key: str, *values) -> int:
        """Add members to a set"""
        try:
            return self.session.sadd(key, *values)
        except Exception:
            return 0
    
    def srem(self, key: str, *values) -> int:
        """Remove members from a set"""
        try:
            return self.session.srem(key, *values)
        except Exception:
            return 0
    
    def smembers(self, key: str) -> set:
        """Get all members of a set"""
        try:
            return self.session.smembers(key)
        except Exception:
            return set()
    
    def sismember(self, key: str, value: str) -> bool:
        """Check if value is a member of set"""
        try:
            return self.session.sismember(key, value)
        except Exception:
            return False
    
    def expire(self, key: str, seconds: int) -> bool:
        """Set expiration time on a key"""
        try:
            return self.session.expire(key, seconds)
        except Exception:
            return False
    
    def ttl(self, key: str) -> int:
        """Get time to live for a key"""
        try:
            return self.session.ttl(key)
        except Exception:
            return -1
    
    def exists(self, key: str) -> bool:
        """Check if key exists"""
        try:
            return bool(self.session.exists(key))
        except Exception:
            return False


# Global Redis client instance
redis_client = RedisClient()
