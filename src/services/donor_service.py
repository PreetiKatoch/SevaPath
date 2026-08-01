"""Donor service for donor management operations"""
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from src.models.donor import Donor, LanguageEnum
from src.models.audit_log import AuditLog, ActionType
from src.utils.auth import hash_password
from src.services.auth_service import auth_service
from src.models.role import UserRole
import uuid
import logging

logger = logging.getLogger(__name__)


class DonorService:
    """Service for donor management operations"""
    
    @staticmethod
    def create_donor(
        db: Session,
        pan: str,
        aadhaar: str,
        name: str,
        email: str,
        phone_number: str,
        password: str,
        address: Optional[str] = None,
        privacy_settings: Optional[Dict[str, bool]] = None,
        preferred_language: LanguageEnum = LanguageEnum.ENGLISH
    ) -> Donor:
        """Create a new donor account
        
        Args:
            db: Database session
            pan: PAN number (validated)
            aadhaar: Aadhaar number (validated)
            name: Donor name
            email: Email address
            phone_number: Phone number
            password: Plain text password
            address: Optional address
            privacy_settings: Optional privacy settings
            preferred_language: Preferred language
            
        Returns:
            Created Donor instance
            
        Raises:
            HTTPException: If donor already exists
            
        Requirements: 10.1, 10.2, 10.3, 4.1
        """
        # Check if donor already exists with same PAN, Aadhaar, or phone number.
        # Note: Fernet encryption is non-deterministic, so we need to decrypt and compare.
        # Decryption happens in its own try/except (skip unreadable/corrupted records) --
        # the duplicate check itself must stay outside that try, or its raise gets
        # silently swallowed by the except.
        all_donors = db.query(Donor).all()

        for existing_donor in all_donors:
            try:
                existing_pan = existing_donor.pan
                existing_aadhaar = existing_donor.aadhaar
                existing_phone = existing_donor.phone_number
            except Exception:
                continue

            if existing_pan == pan or existing_aadhaar == aadhaar:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Donor with this PAN or Aadhaar already exists"
                )
            if existing_phone == phone_number:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="An account with this phone number already exists"
                )
        
        # Create donor
        donor = Donor(
            id=str(uuid.uuid4()),
            name=name,
            address=address,
            password_hash=hash_password(password),
            preferred_language=preferred_language,
            is_active=True,
            # Auto-verified at signup: there's no SMS provider wired up yet to deliver
            # a real OTP, so requiring phone verification would lock every donor out.
            # Swap back to False once send_registration_otp actually sends an SMS.
            is_verified=True
        )
        
        # Set encrypted fields using properties
        donor.pan = pan
        donor.aadhaar = aadhaar
        donor.email = email
        donor.phone_number = phone_number
        
        # Set privacy settings (Requirement 4.1)
        if privacy_settings:
            donor.share_contact_with_ngos = privacy_settings.get('share_contact_with_ngos', False)
            donor.share_contact_with_third_parties = privacy_settings.get('share_contact_with_third_parties', False)
            donor.allow_marketing_communications = privacy_settings.get('allow_marketing_communications', False)
        
        db.add(donor)
        db.commit()
        db.refresh(donor)
        
        logger.info(f"Donor created: {donor.id}")
        
        return donor
    
    @staticmethod
    def get_donor_by_id(db: Session, donor_id: str) -> Optional[Donor]:
        """Get donor by ID
        
        Args:
            db: Database session
            donor_id: Donor ID
            
        Returns:
            Donor instance or None
        """
        return db.query(Donor).filter(Donor.id == donor_id).first()
    
    @staticmethod
    def get_donor_by_phone(db: Session, phone_number: str) -> Optional[Donor]:
        """Get donor by phone number
        
        Args:
            db: Database session
            phone_number: Phone number
            
        Returns:
            Donor instance or None
        """
        # Fernet encryption is non-deterministic, so we can't search by encrypted value
        # We need to decrypt each donor's phone and compare
        all_donors = db.query(Donor).all()
        
        for donor in all_donors:
            try:
                if donor.phone_number == phone_number:
                    return donor
            except Exception:
                continue
        
        return None
    
    @staticmethod
    def update_donor_profile(
        db: Session,
        donor_id: str,
        name: Optional[str] = None,
        address: Optional[str] = None,
        email: Optional[str] = None,
        phone_number: Optional[str] = None,
        preferred_language: Optional[LanguageEnum] = None
    ) -> Donor:
        """Update donor profile information
        
        Args:
            db: Database session
            donor_id: Donor ID
            name: Optional new name
            address: Optional new address
            email: Optional new email
            phone_number: Optional new phone number
            preferred_language: Optional new language preference
            
        Returns:
            Updated Donor instance
            
        Raises:
            HTTPException: If donor not found
        """
        donor = DonorService.get_donor_by_id(db, donor_id)
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Update fields
        if name is not None:
            donor.name = name
        if address is not None:
            donor.address = address
        if email is not None:
            donor.email = email
        if phone_number is not None:
            donor.phone_number = phone_number
        if preferred_language is not None:
            donor.preferred_language = preferred_language
        
        db.commit()
        db.refresh(donor)
        
        logger.info(f"Donor profile updated: {donor_id}")
        
        return donor
    
    @staticmethod
    def update_privacy_settings(
        db: Session,
        donor_id: str,
        share_contact_with_ngos: Optional[bool] = None,
        share_contact_with_third_parties: Optional[bool] = None,
        allow_marketing_communications: Optional[bool] = None
    ) -> Donor:
        """Update donor privacy settings
        
        Args:
            db: Database session
            donor_id: Donor ID
            share_contact_with_ngos: Optional setting
            share_contact_with_third_parties: Optional setting
            allow_marketing_communications: Optional setting
            
        Returns:
            Updated Donor instance
            
        Raises:
            HTTPException: If donor not found
            
        Requirements: 4.2, 4.5
        """
        donor = DonorService.get_donor_by_id(db, donor_id)
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Update privacy settings (Requirement 4.5 - immediate application)
        if share_contact_with_ngos is not None:
            donor.share_contact_with_ngos = share_contact_with_ngos
        if share_contact_with_third_parties is not None:
            donor.share_contact_with_third_parties = share_contact_with_third_parties
        if allow_marketing_communications is not None:
            donor.allow_marketing_communications = allow_marketing_communications
        
        db.commit()
        db.refresh(donor)
        
        # Log privacy setting change
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.DATA_ACCESS,
            user_id=donor_id,
            user_role=UserRole.DONOR.value,
            resource_type="privacy_settings",
            resource_id=donor_id,
            details={
                "share_contact_with_ngos": donor.share_contact_with_ngos,
                "share_contact_with_third_parties": donor.share_contact_with_third_parties,
                "allow_marketing_communications": donor.allow_marketing_communications
            },
            ip_address="unknown"
        )
        db.add(audit_log)
        db.commit()
        
        logger.info(f"Privacy settings updated for donor: {donor_id}")
        
        return donor
    
    @staticmethod
    def verify_donor_account(db: Session, phone_number: str, otp: str) -> Donor:
        """Verify donor account using OTP
        
        Args:
            db: Database session
            phone_number: Phone number
            otp: OTP to verify
            
        Returns:
            Verified Donor instance
            
        Raises:
            HTTPException: If verification fails
            
        Requirements: 10.5
        """
        # Verify OTP
        if not auth_service.verify_registration_otp(phone_number, otp):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired OTP"
            )
        
        # Get donor
        donor = DonorService.get_donor_by_phone(db, phone_number)
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        # Mark as verified
        donor.is_verified = True
        
        db.commit()
        db.refresh(donor)
        
        logger.info(f"Donor account verified: {donor.id}")
        
        return donor
    
    @staticmethod
    def deactivate_donor(db: Session, donor_id: str) -> Donor:
        """Deactivate donor account
        
        Args:
            db: Database session
            donor_id: Donor ID
            
        Returns:
            Deactivated Donor instance
            
        Raises:
            HTTPException: If donor not found
        """
        donor = DonorService.get_donor_by_id(db, donor_id)
        
        if not donor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donor not found"
            )
        
        donor.is_active = False
        
        db.commit()
        db.refresh(donor)
        
        logger.info(f"Donor account deactivated: {donor_id}")
        
        return donor


# Singleton instance
donor_service = DonorService()
