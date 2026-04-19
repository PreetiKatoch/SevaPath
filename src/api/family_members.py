"""Family Members API routes for managing family member profiles and remedies"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Annotated, List
from datetime import datetime
import uuid
from src.database import get_db
from src.schemas.family_member import (
    FamilyMemberCreate,
    FamilyMemberUpdate,
    FamilyMemberResponse,
    FamilyMemberList,
    FamilyMemberListItem
)
from src.schemas.vedic_astrology import RecommendationList
from src.services.family_member_service import FamilyMemberService, FamilyMemberServiceError
from src.services.remedy_recommendation_service import RemedyRecommendationService, RemedyRecommendationError
from src.services.dasha_calculation_service import DashaCalculationService
from src.services.vedic_astrology_service import VedicAstrologyService
from src.services.planetary_mapping_service import PlanetaryMappingService
from src.middleware.auth import require_role, AuthenticatedUser
from src.models.role import UserRole
from src.models.audit_log import AuditLog, ActionType, UserRole as AuditUserRole
from src.utils.trace_logging import trace_execution
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/family-members", tags=["Family Members"])


# ============================================================================
# Error Response Models
# ============================================================================

class ErrorDetail(dict):
    """Error detail with field-specific information"""
    def __init__(self, detail: str, error_code: str, field: str = None):
        super().__init__(detail=detail, error_code=error_code)
        if field:
            self['field'] = field


# ============================================================================
# Family Member CRUD Endpoints
# ============================================================================

@router.post("", response_model=FamilyMemberResponse, status_code=status.HTTP_201_CREATED)
@trace_execution
async def create_family_member(
    family_member_data: FamilyMemberCreate,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Create a new family member.
    
    This endpoint:
    - Creates a family member with encrypted PII
    - Geocodes birth place to coordinates
    - Automatically calculates dasha periods if coordinates available
    - Associates family member with authenticated donor
    
    Requirements: 15.1, 1.1, 1.2, 1.3, 5.1, 5.2
    
    Args:
        family_member_data: Family member creation data
        current_user: Authenticated donor
        db: Database session
        
    Returns:
        Created family member with complete details
        
    Raises:
        400: Validation error
        401: Unauthorized
        500: Server error
    """
    try:
        # Initialize service
        vedic_service = VedicAstrologyService()
        family_member_service = FamilyMemberService(db=db, vedic_service=vedic_service)
        
        # Create family member
        family_member = family_member_service.create_family_member(
            donor_id=current_user.user_id,
            family_member_data=family_member_data
        )
        
        logger.info(f"Created family member {family_member.id} for donor {current_user.user_id}")
        
        return FamilyMemberResponse.model_validate(family_member)
        
    except FamilyMemberServiceError as e:
        logger.error(f"Failed to create family member: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorDetail(
                detail=str(e),
                error_code="FAMILY_MEMBER_CREATION_FAILED"
            )
        )
    except Exception as e:
        logger.error(f"Unexpected error creating family member: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorDetail(
                detail="Failed to create family member",
                error_code="INTERNAL_SERVER_ERROR"
            )
        )


@router.get("", response_model=FamilyMemberList)
@trace_execution
async def list_family_members(
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    include_deleted: bool = Query(False, description="Include soft-deleted family members"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """
    List all family members for the authenticated donor.
    
    This endpoint:
    - Returns family members owned by the authenticated donor
    - Supports pagination with limit and offset
    - Filters out soft-deleted records by default
    - Returns simplified list items with essential information
    
    Requirements: 15.2, 2.1, 2.2, 2.3, 19.3
    
    Args:
        current_user: Authenticated donor
        include_deleted: If True, include soft-deleted family members
        limit: Maximum number of results (1-100)
        offset: Number of results to skip for pagination
        db: Database session
        
    Returns:
        List of family members with total count
        
    Raises:
        401: Unauthorized
        500: Server error
    """
    try:
        # Initialize service
        vedic_service = VedicAstrologyService()
        family_member_service = FamilyMemberService(db=db, vedic_service=vedic_service)
        
        # Get family members
        family_members = family_member_service.get_family_members(
            donor_id=current_user.user_id,
            include_deleted=include_deleted,
            limit=limit,
            offset=offset
        )
        
        # Convert to list items
        list_items = [
            FamilyMemberListItem(
                id=fm.id,
                name=fm.name,
                relationship_type=fm.relationship_type,
                has_complete_birth_details=fm.can_calculate_dasha(),
                current_mahadasha=fm.current_mahadasha
            )
            for fm in family_members
        ]
        
        logger.debug(f"Listed {len(list_items)} family members for donor {current_user.user_id}")
        
        return FamilyMemberList(
            family_members=list_items,
            total_count=len(list_items)
        )
        
    except Exception as e:
        logger.error(f"Unexpected error listing family members: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorDetail(
                detail="Failed to retrieve family members",
                error_code="INTERNAL_SERVER_ERROR"
            )
        )


@router.get("/{family_member_id}", response_model=FamilyMemberResponse)
@trace_execution
async def get_family_member(
    family_member_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Get a specific family member by ID.
    
    This endpoint:
    - Returns complete family member details
    - Verifies ownership before returning data
    - Includes dasha information if calculated
    
    Requirements: 15.3, 2.4, 2.5, 2.6
    
    Args:
        family_member_id: ID of the family member
        current_user: Authenticated donor
        db: Database session
        
    Returns:
        Complete family member details
        
    Raises:
        401: Unauthorized
        403: Forbidden (ownership verification failed)
        404: Family member not found
        500: Server error
    """
    try:
        # Initialize service
        vedic_service = VedicAstrologyService()
        family_member_service = FamilyMemberService(db=db, vedic_service=vedic_service)
        
        # Get family member with ownership check
        family_member = family_member_service.get_family_member_by_id(
            family_member_id=family_member_id,
            donor_id=current_user.user_id
        )
        
        if not family_member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorDetail(
                    detail="Family member not found",
                    error_code="FAMILY_MEMBER_NOT_FOUND"
                )
            )
        
        logger.debug(f"Retrieved family member {family_member_id} for donor {current_user.user_id}")
        
        return FamilyMemberResponse.model_validate(family_member)
        
    except PermissionError as e:
        logger.warning(f"Ownership verification failed: {str(e)}")
        
        # Audit log failed authorization (Requirement 20.4)
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.FAMILY_MEMBER_ACCESS_DENIED,
            user_id=current_user.user_id,
            user_role=AuditUserRole.DONOR,
            resource_type="family_member",
            resource_id=family_member_id,
            details={"reason": "ownership_verification_failed"},
            timestamp=datetime.utcnow()
        )
        db.add(audit_log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=ErrorDetail(
                detail="You do not have permission to access this family member",
                error_code="PERMISSION_DENIED"
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting family member: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorDetail(
                detail="Failed to retrieve family member",
                error_code="INTERNAL_SERVER_ERROR"
            )
        )


@router.put("/{family_member_id}", response_model=FamilyMemberResponse)
@trace_execution
async def update_family_member(
    family_member_id: str,
    update_data: FamilyMemberUpdate,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Update a family member.
    
    This endpoint:
    - Updates family member fields
    - Re-encrypts PII data if changed
    - Invalidates dasha if birth details changed
    - Recalculates dasha if birth details changed and coordinates available
    - Verifies ownership before updating
    
    Requirements: 15.4, 3.1, 3.2, 3.5, 3.6
    
    Args:
        family_member_id: ID of the family member to update
        update_data: Update data (all fields optional)
        current_user: Authenticated donor
        db: Database session
        
    Returns:
        Updated family member details
        
    Raises:
        400: Validation error
        401: Unauthorized
        403: Forbidden (ownership verification failed)
        404: Family member not found
        500: Server error
    """
    try:
        # Initialize service
        vedic_service = VedicAstrologyService()
        family_member_service = FamilyMemberService(db=db, vedic_service=vedic_service)
        
        # Update family member with ownership check
        family_member = family_member_service.update_family_member(
            family_member_id=family_member_id,
            donor_id=current_user.user_id,
            update_data=update_data
        )
        
        logger.info(f"Updated family member {family_member_id} for donor {current_user.user_id}")
        
        return FamilyMemberResponse.model_validate(family_member)
        
    except PermissionError as e:
        logger.warning(f"Ownership verification failed: {str(e)}")
        
        # Audit log failed authorization (Requirement 20.4)
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.FAMILY_MEMBER_ACCESS_DENIED,
            user_id=current_user.user_id,
            user_role=AuditUserRole.DONOR,
            resource_type="family_member",
            resource_id=family_member_id,
            details={"reason": "ownership_verification_failed", "action": "update"},
            timestamp=datetime.utcnow()
        )
        db.add(audit_log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=ErrorDetail(
                detail="You do not have permission to update this family member",
                error_code="PERMISSION_DENIED"
            )
        )
    except FamilyMemberServiceError as e:
        logger.error(f"Failed to update family member: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorDetail(
                detail=str(e),
                error_code="FAMILY_MEMBER_UPDATE_FAILED"
            )
        )
    except Exception as e:
        logger.error(f"Unexpected error updating family member: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorDetail(
                detail="Failed to update family member",
                error_code="INTERNAL_SERVER_ERROR"
            )
        )


@router.delete("/{family_member_id}", status_code=status.HTTP_204_NO_CONTENT)
@trace_execution
async def delete_family_member(
    family_member_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Soft delete a family member.
    
    This endpoint:
    - Soft deletes the family member (sets deleted_at timestamp)
    - Preserves encrypted data for donation history
    - Verifies ownership before deletion
    - Maintains referential integrity with donations
    
    Requirements: 15.5, 4.1, 4.3, 4.4, 4.5
    
    Args:
        family_member_id: ID of the family member to delete
        current_user: Authenticated donor
        db: Database session
        
    Returns:
        204 No Content on success
        
    Raises:
        401: Unauthorized
        403: Forbidden (ownership verification failed)
        404: Family member not found
        500: Server error
    """
    try:
        # Initialize service
        vedic_service = VedicAstrologyService()
        family_member_service = FamilyMemberService(db=db, vedic_service=vedic_service)
        
        # Delete family member with ownership check
        family_member_service.delete_family_member(
            family_member_id=family_member_id,
            donor_id=current_user.user_id
        )
        
        logger.info(f"Soft deleted family member {family_member_id} for donor {current_user.user_id}")
        
        return None
        
    except PermissionError as e:
        logger.warning(f"Ownership verification failed: {str(e)}")
        
        # Audit log failed authorization (Requirement 20.4)
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.FAMILY_MEMBER_ACCESS_DENIED,
            user_id=current_user.user_id,
            user_role=AuditUserRole.DONOR,
            resource_type="family_member",
            resource_id=family_member_id,
            details={"reason": "ownership_verification_failed", "action": "delete"},
            timestamp=datetime.utcnow()
        )
        db.add(audit_log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=ErrorDetail(
                detail="You do not have permission to delete this family member",
                error_code="PERMISSION_DENIED"
            )
        )
    except FamilyMemberServiceError as e:
        logger.error(f"Failed to delete family member: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ErrorDetail(
                detail=str(e),
                error_code="FAMILY_MEMBER_NOT_FOUND"
            )
        )
    except Exception as e:
        logger.error(f"Unexpected error deleting family member: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorDetail(
                detail="Failed to delete family member",
                error_code="INTERNAL_SERVER_ERROR"
            )
        )


# ============================================================================
# Remedy Recommendations Endpoint
# ============================================================================

@router.get("/{family_member_id}/remedies", response_model=RecommendationList)
@trace_execution
async def get_family_member_remedies(
    family_member_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(require_role(UserRole.DONOR))],
    db: Session = Depends(get_db)
):
    """
    Get remedy recommendations for a family member.
    
    This endpoint:
    - Generates remedy recommendations based on family member's dasha
    - Verifies ownership before generating recommendations
    - Returns error if family member has no dasha data
    - Reuses existing remedy recommendation logic
    
    Requirements: 15.6, 6.1, 6.2, 6.3, 6.4, 6.5
    
    Args:
        family_member_id: ID of the family member
        current_user: Authenticated donor
        db: Database session
        
    Returns:
        List of remedy recommendations with NGO mappings
        
    Raises:
        400: Family member has no dasha data
        401: Unauthorized
        403: Forbidden (ownership verification failed)
        404: Family member not found
        500: Server error
    """
    try:
        # Initialize services
        vedic_service = VedicAstrologyService()
        family_member_service = FamilyMemberService(db=db, vedic_service=vedic_service)
        
        # Get family member with ownership check
        family_member = family_member_service.get_family_member_by_id(
            family_member_id=family_member_id,
            donor_id=current_user.user_id
        )
        
        if not family_member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorDetail(
                    detail="Family member not found",
                    error_code="FAMILY_MEMBER_NOT_FOUND"
                )
            )
        
        # Check if family member has dasha data
        if not family_member.current_antardasha:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorDetail(
                    detail="Family member has no dasha data. Please ensure birth details are complete and dasha has been calculated.",
                    error_code="NO_DASHA_DATA"
                )
            )
        
        # Initialize recommendation service
        dasha_service = DashaCalculationService(db=db, vedic_service=vedic_service)
        planetary_service = PlanetaryMappingService(db=db)
        recommendation_service = RemedyRecommendationService(
            db=db,
            dasha_calculation_service=dasha_service,
            planetary_mapping_service=planetary_service
        )
        
        # Generate recommendations for family member
        # Note: The recommendation service will need to be extended to support family members
        # For now, we'll use the planetary mapping service to get remedy items
        remedy_items = planetary_service.get_remedy_items_for_planet(family_member.current_antardasha)
        
        if not remedy_items:
            logger.warning(f"No remedy items found for planet {family_member.current_antardasha}")
            return RecommendationList(
                recommendations=[],
                total_count=0,
                active_count=0
            )
        
        # Convert remedy items to recommendations
        # This is a simplified version - full implementation would generate proper recommendations
        from src.schemas.vedic_astrology import DashaRecommendation
        
        recommendations = []
        for idx, item in enumerate(remedy_items):
            # Get NGO causes for this remedy
            ngo_causes = planetary_service.get_ngo_causes_for_remedy(item.item_name)
            
            # Create recommendation
            recommendation = DashaRecommendation(
                id=f"fm_{family_member_id}_{idx}",
                planet=family_member.current_antardasha,
                remedy_item=item.item_name,
                quantity=item.quantity,
                unit=item.unit,
                equivalent_amount=item.base_price_inr * item.quantity,
                ngo_causes=ngo_causes,
                priority=idx + 1,
                is_active=True,
                expires_at=None,
                created_at=family_member.dasha_last_calculated or family_member.created_at
            )
            recommendations.append(recommendation)
        
        logger.info(f"Generated {len(recommendations)} remedy recommendations for family member {family_member_id}")
        
        return RecommendationList(
            recommendations=recommendations,
            total_count=len(recommendations),
            active_count=len(recommendations)
        )
        
    except PermissionError as e:
        logger.warning(f"Ownership verification failed: {str(e)}")
        
        # Audit log failed authorization (Requirement 20.4)
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.FAMILY_MEMBER_ACCESS_DENIED,
            user_id=current_user.user_id,
            user_role=AuditUserRole.DONOR,
            resource_type="family_member",
            resource_id=family_member_id,
            details={"reason": "ownership_verification_failed", "action": "get_remedies"},
            timestamp=datetime.utcnow()
        )
        db.add(audit_log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=ErrorDetail(
                detail="You do not have permission to access this family member's remedies",
                error_code="PERMISSION_DENIED"
            )
        )
    except HTTPException:
        raise
    except RemedyRecommendationError as e:
        logger.error(f"Failed to generate recommendations: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorDetail(
                detail=str(e),
                error_code="RECOMMENDATION_GENERATION_FAILED"
            )
        )
    except Exception as e:
        logger.error(f"Unexpected error getting family member remedies: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorDetail(
                detail="Failed to retrieve remedy recommendations",
                error_code="INTERNAL_SERVER_ERROR"
            )
        )
