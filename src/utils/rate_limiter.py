"""Rate limiting utilities for API requests"""
from src.redis_client import redis_client
from fastapi import HTTPException, status
from typing import Tuple
import time
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter using Redis for distributed rate limiting"""
    
    @staticmethod
    def check_rate_limit(
        key: str,
        limit: int,
        window_seconds: int
    ) -> Tuple[bool, int, int]:
        """Check if a request is within rate limits
        
        Args:
            key: Unique key for the rate limit (e.g., "api_key:{key_id}:minute")
            limit: Maximum number of requests allowed
            window_seconds: Time window in seconds
            
        Returns:
            Tuple of (is_allowed, current_count, retry_after_seconds)
        """
        try:
            current_time = int(time.time())
            window_start = current_time - window_seconds
            
            # Use Redis sorted set to track requests
            # Score is timestamp, value is unique request ID
            pipe = redis_client.pipeline()
            
            # Remove old entries outside the window
            pipe.zremrangebyscore(key, 0, window_start)
            
            # Count requests in current window
            pipe.zcard(key)
            
            # Add current request
            pipe.zadd(key, {f"{current_time}:{id(key)}": current_time})
            
            # Set expiration on the key
            pipe.expire(key, window_seconds + 10)
            
            results = pipe.execute()
            current_count = results[1]
            
            if current_count >= limit:
                # Calculate retry after time
                # Get the oldest request in the window
                oldest = redis_client.zrange(key, 0, 0, withscores=True)
                if oldest:
                    oldest_time = int(oldest[0][1])
                    retry_after = window_seconds - (current_time - oldest_time)
                else:
                    retry_after = window_seconds
                
                return False, current_count, max(1, retry_after)
            
            return True, current_count + 1, 0
        
        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            # Fail open - allow request if Redis is down
            return True, 0, 0
    
    @staticmethod
    def check_api_key_rate_limit(api_key_id: str, limit_per_minute: int, limit_per_hour: int):
        """Check rate limits for an API key
        
        Args:
            api_key_id: API key ID
            limit_per_minute: Rate limit per minute
            limit_per_hour: Rate limit per hour
            
        Raises:
            HTTPException: If rate limit is exceeded
        """
        # Check minute limit
        minute_key = f"rate_limit:api_key:{api_key_id}:minute"
        is_allowed, count, retry_after = RateLimiter.check_rate_limit(
            minute_key, limit_per_minute, 60
        )
        
        if not is_allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "error": "rate_limit_exceeded",
                    "message": f"Rate limit exceeded: {limit_per_minute} requests per minute",
                    "retry_after": retry_after,
                    "limit": limit_per_minute,
                    "window": "minute"
                }
            )
        
        # Check hour limit
        hour_key = f"rate_limit:api_key:{api_key_id}:hour"
        is_allowed, count, retry_after = RateLimiter.check_rate_limit(
            hour_key, limit_per_hour, 3600
        )
        
        if not is_allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "error": "rate_limit_exceeded",
                    "message": f"Rate limit exceeded: {limit_per_hour} requests per hour",
                    "retry_after": retry_after,
                    "limit": limit_per_hour,
                    "window": "hour"
                }
            )
