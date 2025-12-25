"""Authentication middleware and dependencies"""
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, APIKeyHeader
from typing import Optional, Annotated
from src.utils.auth import decode_token
from src.utils.session import session_manager
from src.models.role import UserRole, Permission, has_permission
from src.models.audit_log import AuditLog, ActionType
from src.database import get_db
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)

# Security schemes
security = HTTPBearer()
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


class AuthenticatedUser:
    """Represents an authenticated user"""
    
    def __init__(self, user_id: str, role: UserRole, session_id: Optional[str] = None):
        self.user_id = user_id
        self.role = role
        self.session_id = session_id
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has a specific permission"""
        return has_permission(self.role, permission)
    
    def __repr__(self):
        return f"<AuthenticatedUser(user_id={self.user_id}, role={self.role})>"


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    x_session_id: Optional[str] = Header(None)
) -> AuthenticatedUser:
    """Dependency to get the current authenticated user from JWT token
    
    Args:
        credentials: HTTP Bearer token credentials
        x_session_id: Optional session ID from header
        
    Returns:
        AuthenticatedUser instance
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload is None:
        logger.warning("Invalid or expired token")
        raise credentials_exception
    
    # Verify token type
    token_type = payload.get("type")
    if token_type != "access":
        logger.warning(f"Invalid token type: {token_type}")
        raise credentials_exception
    
    # Extract user information
    user_id: str = payload.get("sub")
    user_role: str = payload.get("role")
    
    if user_id is None or user_role is None:
        logger.warning("Token missing required claims")
        raise credentials_exception
    
    try:
        role = UserRole(user_role)
    except ValueError:
        logger.warning(f"Invalid user role: {user_role}")
        raise credentials_exception
    
    # Verify session if session_id is provided
    if x_session_id:
        session_data = session_manager.get_session(x_session_id)
        if session_data is None or session_data.get("user_id") != user_id:
            logger.warning(f"Invalid session for user {user_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired session"
            )
    
    return AuthenticatedUser(user_id=user_id, role=role, session_id=x_session_id)


async def get_current_active_user(
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Session = Depends(get_db)
) -> AuthenticatedUser:
    """Dependency to get current active user and verify account status
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        AuthenticatedUser instance
        
    Raises:
        HTTPException: If user account is inactive
    """
    # Check if user is active based on role
    if current_user.role == UserRole.DONOR:
        from src.models.donor import Donor
        donor = db.query(Donor).filter(Donor.id == current_user.user_id).first()
        if not donor or not donor.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user account"
            )
    elif current_user.role == UserRole.NGO:
        from src.models.ngo import NGO, NGOStatus
        ngo = db.query(NGO).filter(NGO.id == current_user.user_id).first()
        if not ngo or ngo.status == NGOStatus.SUSPENDED:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="NGO account is suspended or not found"
            )
    
    return current_user


def require_permission(permission: Permission):
    """Dependency factory to require a specific permission
    
    Args:
        permission: Required permission
        
    Returns:
        Dependency function
    """
    async def permission_checker(
        current_user: Annotated[AuthenticatedUser, Depends(get_current_active_user)],
        db: Session = Depends(get_db)
    ) -> AuthenticatedUser:
        """Check if user has required permission"""
        if not current_user.has_permission(permission):
            # Log unauthorized access attempt
            try:
                audit_log = AuditLog(
                    action_type=ActionType.UNAUTHORIZED_ACCESS_ATTEMPT,
                    user_id=current_user.user_id,
                    user_role=current_user.role.value,
                    resource_type="permission",
                    resource_id=permission.value,
                    details={"required_permission": permission.value},
                    ip_address="unknown"  # Should be extracted from request
                )
                db.add(audit_log)
                db.commit()
            except Exception as e:
                logger.error(f"Failed to log unauthorized access: {e}")
            
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission.value} required"
            )
        
        return current_user
    
    return permission_checker


def require_role(role: UserRole):
    """Dependency factory to require a specific role
    
    Args:
        role: Required role
        
    Returns:
        Dependency function
    """
    async def role_checker(
        current_user: Annotated[AuthenticatedUser, Depends(get_current_active_user)]
    ) -> AuthenticatedUser:
        """Check if user has required role"""
        if current_user.role != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {role.value} required"
            )
        return current_user
    
    return role_checker




class APIKeyUser:
    """Represents an authenticated API key user"""
    
    def __init__(self, ngo_id: str, api_key_id: str):
        self.ngo_id = ngo_id
        self.api_key_id = api_key_id
        self.role = UserRole.NGO
    
    def __repr__(self):
        return f"<APIKeyUser(ngo_id={self.ngo_id}, api_key_id={self.api_key_id})>"


async def get_api_key_user(
    api_key: Optional[str] = Depends(api_key_header),
    db: Session = Depends(get_db)
) -> APIKeyUser:
    """Dependency to authenticate requests using API key
    
    Args:
        api_key: API key from header
        db: Database session
        
    Returns:
        APIKeyUser instance
        
    Raises:
        HTTPException: If API key is invalid or missing
    """
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required",
            headers={"WWW-Authenticate": "ApiKey"}
        )
    
    # Import here to avoid circular dependency
    from src.services.api_key_service import APIKeyService
    
    # Verify API key
    api_key_record = APIKeyService.verify_api_key(db, api_key)
    
    if not api_key_record:
        logger.warning(f"Invalid API key attempt")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired API key",
            headers={"WWW-Authenticate": "ApiKey"}
        )
    
    return APIKeyUser(ngo_id=api_key_record.ngo_id, api_key_id=api_key_record.id)
