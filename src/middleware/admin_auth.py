"""Admin authentication middleware for JWT protection"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated
from sqlalchemy.orm import Session
from src.database import get_db
from src.models.admin_user import AdminUser
from src.utils.auth import decode_token
import logging

logger = logging.getLogger(__name__)

# Security scheme for admin endpoints
admin_security = HTTPBearer()


async def get_current_admin_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(admin_security)],
    db: Session = Depends(get_db)
) -> AdminUser:
    """Dependency to get the current authenticated admin user from JWT token
    
    Args:
        credentials: HTTP Bearer token credentials
        db: Database session
        
    Returns:
        AdminUser instance
        
    Raises:
        HTTPException: If token is invalid, expired, or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload is None:
        logger.warning("Invalid or expired admin token")
        raise credentials_exception
    
    # Extract admin information from token
    admin_id: str = payload.get("sub")
    username: str = payload.get("username")
    role: str = payload.get("role")
    
    if admin_id is None or username is None:
        logger.warning("Admin token missing required claims")
        raise credentials_exception
    
    # Fetch admin user from database
    admin = db.query(AdminUser).filter(
        AdminUser.id == admin_id,
        AdminUser.username == username
    ).first()
    
    if admin is None:
        logger.warning(f"Admin user not found: {admin_id}")
        raise credentials_exception
    
    # Check if admin is active
    if not admin.is_active:
        logger.warning(f"Inactive admin user attempted access: {admin.username}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is inactive"
        )
    
    return admin


def require_admin_role(required_role: str = "super_admin"):
    """Dependency factory to require a specific admin role
    
    Args:
        required_role: Required admin role (default: super_admin)
        
    Returns:
        Dependency function
    """
    async def role_checker(
        current_admin: Annotated[AdminUser, Depends(get_current_admin_user)]
    ) -> AdminUser:
        """Check if admin has required role"""
        if current_admin.role != required_role:
            logger.warning(
                f"Admin {current_admin.username} attempted access requiring role {required_role}, "
                f"but has role {current_admin.role}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Admin role '{required_role}' required"
            )
        return current_admin
    
    return role_checker
