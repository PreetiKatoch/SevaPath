"""Role and Permission models for RBAC"""
from sqlalchemy import Column, String, Boolean, Table, ForeignKey
from sqlalchemy.orm import relationship
from src.database import Base
from src.models.base import TimestampMixin
import enum


class UserRole(str, enum.Enum):
    """User roles in the system"""
    DONOR = "donor"
    NGO = "ngo"
    COMPLIANCE_OFFICER = "compliance_officer"
    ADMIN = "admin"


class Permission(str, enum.Enum):
    """System permissions"""
    # Donor permissions
    MAKE_DONATION = "make_donation"
    VIEW_OWN_DONATIONS = "view_own_donations"
    MANAGE_OWN_PROFILE = "manage_own_profile"
    DOWNLOAD_RECEIPTS = "download_receipts"
    REPORT_FRAUD = "report_fraud"
    
    # NGO permissions
    CREATE_CAMPAIGN = "create_campaign"
    MANAGE_CAMPAIGNS = "manage_campaigns"
    VIEW_DONATIONS_RECEIVED = "view_donations_received"
    CONFIGURE_RECEIPTS = "configure_receipts"
    VIEW_ANALYTICS = "view_analytics"
    REGISTER_PAYMENT_IDENTIFIERS = "register_payment_identifiers"
    
    # Compliance Officer permissions
    VERIFY_NGO = "verify_ngo"
    VIEW_ALL_TRANSACTIONS = "view_all_transactions"
    ACCESS_AUDIT_LOGS = "access_audit_logs"
    GENERATE_COMPLIANCE_REPORTS = "generate_compliance_reports"
    MANAGE_EXCEPTIONS = "manage_exceptions"
    ACCESS_SENSITIVE_DATA = "access_sensitive_data"
    
    # Admin permissions
    MANAGE_USERS = "manage_users"
    MANAGE_ROLES = "manage_roles"
    SYSTEM_CONFIGURATION = "system_configuration"


# Role-Permission mapping
ROLE_PERMISSIONS = {
    UserRole.DONOR: [
        Permission.MAKE_DONATION,
        Permission.VIEW_OWN_DONATIONS,
        Permission.MANAGE_OWN_PROFILE,
        Permission.DOWNLOAD_RECEIPTS,
        Permission.REPORT_FRAUD,
    ],
    UserRole.NGO: [
        Permission.CREATE_CAMPAIGN,
        Permission.MANAGE_CAMPAIGNS,
        Permission.VIEW_DONATIONS_RECEIVED,
        Permission.CONFIGURE_RECEIPTS,
        Permission.VIEW_ANALYTICS,
        Permission.REGISTER_PAYMENT_IDENTIFIERS,
        Permission.MANAGE_OWN_PROFILE,
    ],
    UserRole.COMPLIANCE_OFFICER: [
        Permission.VERIFY_NGO,
        Permission.VIEW_ALL_TRANSACTIONS,
        Permission.ACCESS_AUDIT_LOGS,
        Permission.GENERATE_COMPLIANCE_REPORTS,
        Permission.MANAGE_EXCEPTIONS,
        Permission.ACCESS_SENSITIVE_DATA,
    ],
    UserRole.ADMIN: [
        # Admin has all permissions
        *list(Permission)
    ]
}


def has_permission(user_role: UserRole, permission: Permission) -> bool:
    """Check if a role has a specific permission
    
    Args:
        user_role: User role to check
        permission: Permission to verify
        
    Returns:
        True if role has permission, False otherwise
    """
    return permission in ROLE_PERMISSIONS.get(user_role, [])


def get_role_permissions(user_role: UserRole) -> list[Permission]:
    """Get all permissions for a role
    
    Args:
        user_role: User role
        
    Returns:
        List of permissions for the role
    """
    return ROLE_PERMISSIONS.get(user_role, [])

