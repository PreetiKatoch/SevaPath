"""Admin authentication API routes"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Annotated
from datetime import datetime
from src.database import get_db
from src.models.admin_user import AdminUser
from src.utils.auth import verify_password, create_access_token
from src.middleware.admin_auth import get_current_admin_user
from src.config import settings
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin/auth", tags=["Admin Authentication"])


class AdminLoginRequest(BaseModel):
    """Admin login request schema"""
    username: str
    password: str


class AdminLoginResponse(BaseModel):
    """Admin login response schema"""
    access_token: str
    token_type: str
    expires_in: int
    admin_id: str
    username: str
    role: str


class AdminUserResponse(BaseModel):
    """Admin user response schema"""
    admin_id: str
    username: str
    email: str
    role: str
    is_active: bool
    last_login: datetime | None


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool


@router.post("/login", response_model=AdminLoginResponse)
async def admin_login(
    request: Request,
    login_data: AdminLoginRequest,
    db: Session = Depends(get_db)
):
    """Admin login endpoint
    
    Authenticates an admin user using username and password.
    Returns JWT access token with 30-minute expiry.
    
    Requirements: BR-1, NFR-2
    """
    # Find admin user by username
    admin = db.query(AdminUser).filter(
        AdminUser.username == login_data.username,
        AdminUser.is_active == True
    ).first()
    
    if not admin:
        logger.warning(f"Admin login failed: user not found - {login_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Verify password
    if not verify_password(login_data.password, admin.password_hash):
        logger.warning(f"Admin login failed: invalid password - {admin.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Update last login timestamp
    admin.last_login = datetime.now()
    db.commit()
    
    # Create JWT token with 30-minute expiry
    from datetime import timedelta
    token_data = {
        "sub": admin.id,
        "username": admin.username,
        "role": admin.role
    }
    access_token = create_access_token(token_data, expires_delta=timedelta(minutes=30))
    
    logger.info(f"Admin user logged in successfully: {admin.username}")
    
    return AdminLoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=30 * 60,  # 30 minutes in seconds
        admin_id=admin.id,
        username=admin.username,
        role=admin.role
    )


@router.post("/logout", response_model=MessageResponse)
async def admin_logout(
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)],
    db: Session = Depends(get_db)
):
    """Admin logout endpoint
    
    Logs out the current admin user.
    Note: JWT tokens are stateless, so logout is handled client-side by discarding the token.
    
    Requirements: BR-1
    """
    logger.info(f"Admin user logged out: {current_admin.username}")
    
    return MessageResponse(
        message="Logged out successfully",
        success=True
    )


@router.get("/me", response_model=AdminUserResponse)
async def get_current_admin(
    current_admin: Annotated[AdminUser, Depends(get_current_admin_user)]
):
    """Get current admin user information
    
    Returns information about the currently authenticated admin user.
    
    Requirements: BR-1
    """
    return AdminUserResponse(
        admin_id=current_admin.id,
        username=current_admin.username,
        email=current_admin.email,
        role=current_admin.role,
        is_active=current_admin.is_active,
        last_login=current_admin.last_login
    )
