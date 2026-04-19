"""
Trace Logging Utility
Provides decorators and utilities for detailed execution tracing
"""
import logging
import functools
import time
from typing import Any, Callable
import os
from datetime import datetime

# Configure trace logging
ENABLE_TRACE_LOGGING = os.getenv("ENABLE_TRACE_LOGGING", "false").lower() == "true"

# Configure logger
logger = logging.getLogger("trace")
logger.setLevel(logging.DEBUG if ENABLE_TRACE_LOGGING else logging.INFO)


def trace_execution(func: Callable) -> Callable:
    """
    Decorator to trace function execution
    
    Logs:
    - Function entry with parameters
    - Function exit with return value
    - Execution time
    - Any exceptions
    
    Supports both sync and async functions.
    
    Usage:
        @trace_execution
        def my_function(param1, param2):
            return result
        
        @trace_execution
        async def my_async_function(param1, param2):
            return result
    """
    import asyncio
    import inspect
    
    # Check if function is async
    is_async = asyncio.iscoroutinefunction(func)
    
    if is_async:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            if not ENABLE_TRACE_LOGGING:
                return await func(*args, **kwargs)
            
            func_logger = logging.getLogger(func.__module__)
            func_name = f"{func.__module__}.{func.__name__}"
            
            # Log entry
            func_logger.info(f"→ ENTER {func_name}")
            
            # Log parameters (sanitize sensitive data)
            safe_args = _sanitize_args(args)
            safe_kwargs = _sanitize_kwargs(kwargs)
            func_logger.debug(f"  Args: {safe_args}")
            func_logger.debug(f"  Kwargs: {safe_kwargs}")
            
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                elapsed = time.time() - start_time
                
                # Log exit
                func_logger.info(f"← EXIT {func_name} ({elapsed:.3f}s)")
                
                # Log result (sanitize sensitive data)
                safe_result = _sanitize_result(result)
                func_logger.debug(f"  Result: {safe_result}")
                
                return result
                
            except Exception as e:
                elapsed = time.time() - start_time
                func_logger.error(f"✗ ERROR {func_name} ({elapsed:.3f}s): {type(e).__name__}: {e}")
                raise
        
        return async_wrapper
    else:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if not ENABLE_TRACE_LOGGING:
                return func(*args, **kwargs)
            
            func_logger = logging.getLogger(func.__module__)
            func_name = f"{func.__module__}.{func.__name__}"
            
            # Log entry
            func_logger.info(f"→ ENTER {func_name}")
            
            # Log parameters (sanitize sensitive data)
            safe_args = _sanitize_args(args)
            safe_kwargs = _sanitize_kwargs(kwargs)
            func_logger.debug(f"  Args: {safe_args}")
            func_logger.debug(f"  Kwargs: {safe_kwargs}")
            
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                elapsed = time.time() - start_time
                
                # Log exit
                func_logger.info(f"← EXIT {func_name} ({elapsed:.3f}s)")
                
                # Log result (sanitize sensitive data)
                safe_result = _sanitize_result(result)
                func_logger.debug(f"  Result: {safe_result}")
                
                return result
                
            except Exception as e:
                elapsed = time.time() - start_time
                func_logger.error(f"✗ ERROR {func_name} ({elapsed:.3f}s): {type(e).__name__}: {e}")
                raise
        
        return wrapper


def log_db_operation(operation: str, table: str, record_id: str = None, details: dict = None):
    """
    Log database operations
    
    Args:
        operation: Type of operation (INSERT, UPDATE, DELETE, SELECT)
        table: Table name
        record_id: Optional record ID
        details: Optional additional details
    
    Usage:
        log_db_operation("INSERT", "donations", donation_id)
        log_db_operation("UPDATE", "donations", donation_id, {"status": "COMPLETED"})
    """
    if not ENABLE_TRACE_LOGGING:
        return
    
    db_logger = logging.getLogger("database")
    
    msg = f"DB: {operation} on {table}"
    if record_id:
        msg += f" [ID: {record_id}]"
    if details:
        safe_details = _sanitize_dict(details)
        msg += f" {safe_details}"
    
    db_logger.info(msg)


def log_api_request(method: str, endpoint: str, status_code: int = None, duration: float = None):
    """
    Log API requests
    
    Args:
        method: HTTP method (GET, POST, etc.)
        endpoint: API endpoint path
        status_code: HTTP status code
        duration: Request duration in seconds
    
    Usage:
        log_api_request("POST", "/api/donations/one-time", 201, 0.523)
    """
    if not ENABLE_TRACE_LOGGING:
        return
    
    api_logger = logging.getLogger("api")
    
    msg = f"API: {method} {endpoint}"
    if status_code:
        msg += f" → {status_code}"
    if duration:
        msg += f" ({duration:.3f}s)"
    
    api_logger.info(msg)


def _sanitize_args(args: tuple) -> tuple:
    """Sanitize function arguments to remove sensitive data"""
    return tuple(_sanitize_value(arg) for arg in args)


def _sanitize_kwargs(kwargs: dict) -> dict:
    """Sanitize keyword arguments to remove sensitive data"""
    return {k: _sanitize_value(v) for k, v in kwargs.items()}


def _sanitize_dict(data: dict) -> dict:
    """Sanitize dictionary to remove sensitive data"""
    sensitive_keys = {
        'password', 'token', 'secret', 'key', 'api_key', 
        'access_token', 'refresh_token', 'signature',
        'razorpay_key_secret', 'webhook_secret'
    }
    
    return {
        k: '***REDACTED***' if any(s in k.lower() for s in sensitive_keys) else v
        for k, v in data.items()
    }


def _sanitize_value(value: Any) -> Any:
    """Sanitize a single value"""
    if isinstance(value, dict):
        return _sanitize_dict(value)
    elif isinstance(value, (list, tuple)):
        return type(value)(_sanitize_value(v) for v in value)
    elif isinstance(value, str) and len(value) > 100:
        return f"{value[:100]}... (truncated)"
    else:
        return value


def _sanitize_result(result: Any) -> Any:
    """Sanitize function result"""
    if isinstance(result, dict):
        return _sanitize_dict(result)
    elif isinstance(result, (list, tuple)) and len(result) > 5:
        return f"[{len(result)} items]"
    else:
        return _sanitize_value(result)


def get_trace_status() -> dict:
    """Get current trace logging status"""
    return {
        "enabled": ENABLE_TRACE_LOGGING,
        "timestamp": datetime.utcnow().isoformat(),
        "loggers": {
            "trace": logger.level,
            "database": logging.getLogger("database").level,
            "api": logging.getLogger("api").level,
        }
    }


# Export main functions
__all__ = [
    'trace_execution',
    'log_db_operation',
    'log_api_request',
    'get_trace_status',
    'ENABLE_TRACE_LOGGING'
]
