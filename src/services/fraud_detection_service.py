"""Fraud detection service for QR code and VPA verification"""
from typing import Optional, List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from src.models.ngo import NGO, NGOStatus
from src.models.fraud_alert import FraudAlert, FraudAlertType, FraudAlertStatus
from src.models.audit_log import AuditLog, ActionType
from src.models.audit_log import UserRole as AuditUserRole
from datetime import datetime
import uuid
import logging
import difflib
import re

logger = logging.getLogger(__name__)


class VerificationResult:
    """Result of QR code or VPA verification"""
    
    def __init__(
        self,
        is_valid: bool,
        ngo_id: Optional[str] = None,
        ngo_name: Optional[str] = None,
        confidence: str = "high",
        warnings: Optional[List[str]] = None
    ):
        self.is_valid = is_valid
        self.ngo_id = ngo_id
        self.ngo_name = ngo_name
        self.confidence = confidence
        self.warnings = warnings or []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "is_valid": self.is_valid,
            "ngo_id": self.ngo_id,
            "ngo_name": self.ngo_name,
            "confidence": self.confidence,
            "warnings": self.warnings
        }


class FraudDetectionService:
    """Service for fraud detection and payment identifier verification"""
    
    # Similarity threshold for impersonation detection (0.0 to 1.0)
    SIMILARITY_THRESHOLD = 0.85
    
    @staticmethod
    def verify_qr_code(
        db: Session,
        qr_data: str,
        user_id: Optional[str] = None
    ) -> VerificationResult:
        """Verify QR code against registered NGO identifiers
        
        Args:
            db: Database session
            qr_data: QR code data to verify
            user_id: Optional user ID for audit logging
            
        Returns:
            VerificationResult with validation status and NGO details
            
        Requirements: 3.1, 3.3, 3.4
        """
        # Log verification lookup (Requirement 20.1)
        if user_id:
            audit_log = AuditLog(
                id=str(uuid.uuid4()),
                action_type=ActionType.VERIFICATION_LOOKUP,
                user_id=user_id,
                user_role=AuditUserRole.DONOR.value,
                resource_type="qr_code",
                resource_id=None,
                details={"qr_data": qr_data[:50]},  # Truncate for privacy
                ip_address="unknown"
            )
            db.add(audit_log)
        
        # Search for NGO with this QR code
        ngos = db.query(NGO).filter(
            NGO.status == NGOStatus.APPROVED
        ).all()
        
        for ngo in ngos:
            if qr_data in ngo.official_qr_codes:
                logger.info(f"Valid QR code verified for NGO: {ngo.id}")
                return VerificationResult(
                    is_valid=True,
                    ngo_id=ngo.id,
                    ngo_name=ngo.name,
                    confidence="high"
                )
        
        # QR code not found - generate fraud alert (Requirement 3.3, 15.5)
        logger.warning(f"Unregistered QR code detected: {qr_data[:50]}")
        
        # Check for similar identifiers (impersonation detection)
        similar_ngos = FraudDetectionService._detect_similar_identifiers(
            db, qr_data, "qr_code"
        )
        
        warnings = ["This QR code is not registered with any verified NGO."]
        if similar_ngos:
            warnings.append(
                f"Warning: This identifier is similar to {len(similar_ngos)} registered NGO(s). "
                "This may be an impersonation attempt."
            )
        
        # Create fraud alert
        fraud_alert = FraudAlert(
            id=str(uuid.uuid4()),
            alert_type=FraudAlertType.UNREGISTERED_IDENTIFIER,
            ngo_id=None,
            suspicious_identifier=qr_data,
            identifier_type="qr_code",
            confidence_score="medium" if similar_ngos else "low",
            details={
                "similar_ngos": [ngo.id for ngo in similar_ngos],
                "detected_at": datetime.utcnow().isoformat()
            },
            status=FraudAlertStatus.ACTIVE
        )
        db.add(fraud_alert)
        
        # If similar NGOs found, create impersonation alerts
        for similar_ngo in similar_ngos:
            FraudDetectionService._create_impersonation_alert(
                db, qr_data, "qr_code", similar_ngo
            )
        
        db.commit()
        
        return VerificationResult(
            is_valid=False,
            confidence="low",
            warnings=warnings
        )
    
    @staticmethod
    def verify_vpa(
        db: Session,
        vpa: str,
        user_id: Optional[str] = None
    ) -> VerificationResult:
        """Verify VPA against registered NGO identifiers
        
        Args:
            db: Database session
            vpa: VPA to verify
            user_id: Optional user ID for audit logging
            
        Returns:
            VerificationResult with validation status and NGO details
            
        Requirements: 3.2, 3.3, 3.4
        """
        # Normalize VPA
        vpa = vpa.strip().lower()
        
        # Log verification lookup (Requirement 20.1)
        if user_id:
            audit_log = AuditLog(
                id=str(uuid.uuid4()),
                action_type=ActionType.VERIFICATION_LOOKUP,
                user_id=user_id,
                user_role=AuditUserRole.DONOR.value,
                resource_type="vpa",
                resource_id=None,
                details={"vpa": vpa},
                ip_address="unknown"
            )
            db.add(audit_log)
        
        # Search for NGO with this VPA
        ngos = db.query(NGO).filter(
            NGO.status == NGOStatus.APPROVED
        ).all()
        
        for ngo in ngos:
            # Normalize stored VPAs for comparison
            normalized_vpas = [v.strip().lower() for v in ngo.official_vpas]
            if vpa in normalized_vpas:
                logger.info(f"Valid VPA verified for NGO: {ngo.id}")
                return VerificationResult(
                    is_valid=True,
                    ngo_id=ngo.id,
                    ngo_name=ngo.name,
                    confidence="high"
                )
        
        # VPA not found - generate fraud alert (Requirement 3.3, 15.5)
        logger.warning(f"Unregistered VPA detected: {vpa}")
        
        # Check for similar identifiers (impersonation detection)
        similar_ngos = FraudDetectionService._detect_similar_identifiers(
            db, vpa, "vpa"
        )
        
        warnings = ["This VPA is not registered with any verified NGO."]
        if similar_ngos:
            warnings.append(
                f"Warning: This VPA is similar to {len(similar_ngos)} registered NGO(s). "
                "This may be an impersonation attempt."
            )
        
        # Create fraud alert
        fraud_alert = FraudAlert(
            id=str(uuid.uuid4()),
            alert_type=FraudAlertType.UNREGISTERED_IDENTIFIER,
            ngo_id=None,
            suspicious_identifier=vpa,
            identifier_type="vpa",
            confidence_score="medium" if similar_ngos else "low",
            details={
                "similar_ngos": [ngo.id for ngo in similar_ngos],
                "detected_at": datetime.utcnow().isoformat()
            },
            status=FraudAlertStatus.ACTIVE
        )
        db.add(fraud_alert)
        
        # If similar NGOs found, create impersonation alerts
        for similar_ngo in similar_ngos:
            FraudDetectionService._create_impersonation_alert(
                db, vpa, "vpa", similar_ngo
            )
        
        db.commit()
        
        return VerificationResult(
            is_valid=False,
            confidence="low",
            warnings=warnings
        )
    
    @staticmethod
    def _detect_similar_identifiers(
        db: Session,
        identifier: str,
        identifier_type: str
    ) -> List[NGO]:
        """Detect NGOs with similar identifiers (impersonation detection)
        
        Args:
            db: Database session
            identifier: Identifier to check
            identifier_type: Type of identifier (qr_code or vpa)
            
        Returns:
            List of NGOs with similar identifiers
            
        Requirements: 15.1
        """
        similar_ngos = []
        
        # Get all approved NGOs
        ngos = db.query(NGO).filter(
            NGO.status == NGOStatus.APPROVED
        ).all()
        
        for ngo in ngos:
            # Get the appropriate identifier list
            if identifier_type == "qr_code":
                ngo_identifiers = ngo.official_qr_codes
            elif identifier_type == "vpa":
                ngo_identifiers = [v.strip().lower() for v in ngo.official_vpas]
            else:
                continue
            
            # Check similarity with each identifier
            for ngo_identifier in ngo_identifiers:
                similarity = difflib.SequenceMatcher(
                    None,
                    identifier.lower(),
                    ngo_identifier.lower()
                ).ratio()
                
                if similarity >= FraudDetectionService.SIMILARITY_THRESHOLD:
                    similar_ngos.append(ngo)
                    logger.warning(
                        f"Similar identifier detected: {identifier} ~ {ngo_identifier} "
                        f"(similarity: {similarity:.2f}) for NGO: {ngo.id}"
                    )
                    break  # Only add NGO once
        
        return similar_ngos
    
    @staticmethod
    def _create_impersonation_alert(
        db: Session,
        suspicious_identifier: str,
        identifier_type: str,
        target_ngo: NGO
    ) -> FraudAlert:
        """Create an impersonation alert for an NGO
        
        Args:
            db: Database session
            suspicious_identifier: The suspicious identifier
            identifier_type: Type of identifier
            target_ngo: NGO being impersonated
            
        Returns:
            Created FraudAlert
            
        Requirements: 15.1, 15.2, 15.3
        """
        # Check if similar alert already exists
        existing_alert = db.query(FraudAlert).filter(
            FraudAlert.ngo_id == target_ngo.id,
            FraudAlert.suspicious_identifier == suspicious_identifier,
            FraudAlert.status == FraudAlertStatus.ACTIVE
        ).first()
        
        if existing_alert:
            return existing_alert
        
        # Create new alert
        fraud_alert = FraudAlert(
            id=str(uuid.uuid4()),
            alert_type=FraudAlertType.IMPERSONATION_DETECTED,
            ngo_id=target_ngo.id,
            suspicious_identifier=suspicious_identifier,
            identifier_type=identifier_type,
            confidence_score="high",
            details={
                "target_ngo_name": target_ngo.name,
                "detected_at": datetime.utcnow().isoformat(),
                "impersonation_details": f"Suspicious {identifier_type} similar to registered identifiers"
            },
            similar_to_ngo_id=target_ngo.id,
            status=FraudAlertStatus.ACTIVE
        )
        db.add(fraud_alert)
        
        # Log fraud alert generation
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.FRAUD_ALERT_GENERATED,
            user_id="system",
            user_role=AuditUserRole.SYSTEM.value,
            resource_type="fraud_alert",
            resource_id=fraud_alert.id,
            details={
                "alert_type": fraud_alert.alert_type.value,
                "ngo_id": target_ngo.id,
                "ngo_name": target_ngo.name,
                "suspicious_identifier": suspicious_identifier
            },
            ip_address="system"
        )
        db.add(audit_log)
        
        logger.warning(
            f"Impersonation alert created for NGO {target_ngo.id}: "
            f"suspicious {identifier_type} detected"
        )
        
        # TODO: Send notification to NGO (Requirement 15.2)
        # This would integrate with notification service
        
        return fraud_alert
    
    @staticmethod
    def register_official_identifier(
        db: Session,
        ngo_id: str,
        identifier_type: str,
        identifier_value: str,
        user_id: str
    ) -> NGO:
        """Register official payment identifier for an NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            identifier_type: Type of identifier (qr_code or vpa)
            identifier_value: Identifier value
            user_id: ID of user registering the identifier
            
        Returns:
            Updated NGO instance
            
        Raises:
            HTTPException: If NGO not found or invalid identifier type
            
        Requirements: 15.4
        """
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        
        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO not found"
            )
        
        if ngo.status != NGOStatus.APPROVED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only approved NGOs can register payment identifiers"
            )
        
        # Normalize identifier
        if identifier_type == "vpa":
            identifier_value = identifier_value.strip().lower()
        
        # Add identifier
        if identifier_type == "qr_code":
            if identifier_value not in ngo.official_qr_codes:
                ngo.official_qr_codes.append(identifier_value)
                from sqlalchemy.orm.attributes import flag_modified
                flag_modified(ngo, "official_qr_codes")
        elif identifier_type == "vpa":
            # Check if VPA already exists (case-insensitive)
            normalized_vpas = [v.strip().lower() for v in ngo.official_vpas]
            if identifier_value not in normalized_vpas:
                ngo.official_vpas.append(identifier_value)
                from sqlalchemy.orm.attributes import flag_modified
                flag_modified(ngo, "official_vpas")
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid identifier type. Must be 'qr_code' or 'vpa'"
            )
        
        # Log registration
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.DATA_ACCESS,
            user_id=user_id,
            user_role=AuditUserRole.NGO_ADMIN.value,
            resource_type="payment_identifier",
            resource_id=ngo_id,
            details={
                "action": "register_identifier",
                "identifier_type": identifier_type,
                "identifier_value": identifier_value[:50]  # Truncate for privacy
            },
            ip_address="unknown"
        )
        db.add(audit_log)
        
        db.commit()
        db.refresh(ngo)
        
        logger.info(
            f"Payment identifier registered for NGO {ngo_id}: "
            f"{identifier_type} = {identifier_value[:50]}"
        )
        
        return ngo
    
    @staticmethod
    def get_fraud_alerts_for_ngo(
        db: Session,
        ngo_id: str,
        status_filter: Optional[FraudAlertStatus] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[FraudAlert]:
        """Get fraud alerts for a specific NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            status_filter: Optional status filter
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of fraud alerts
            
        Requirements: 15.3
        """
        query = db.query(FraudAlert).filter(
            FraudAlert.ngo_id == ngo_id
        )
        
        if status_filter:
            query = query.filter(FraudAlert.status == status_filter)
        
        return query.order_by(
            FraudAlert.created_at.desc()
        ).limit(limit).offset(offset).all()
    
    @staticmethod
    def get_all_fraud_alerts(
        db: Session,
        status_filter: Optional[FraudAlertStatus] = None,
        alert_type_filter: Optional[FraudAlertType] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[FraudAlert]:
        """Get all fraud alerts (for compliance officers)
        
        Args:
            db: Database session
            status_filter: Optional status filter
            alert_type_filter: Optional alert type filter
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of fraud alerts
        """
        query = db.query(FraudAlert)
        
        if status_filter:
            query = query.filter(FraudAlert.status == status_filter)
        
        if alert_type_filter:
            query = query.filter(FraudAlert.alert_type == alert_type_filter)
        
        return query.order_by(
            FraudAlert.created_at.desc()
        ).limit(limit).offset(offset).all()
    
    @staticmethod
    def resolve_fraud_alert(
        db: Session,
        alert_id: str,
        resolved_by: str,
        resolution_notes: str,
        is_false_positive: bool = False
    ) -> FraudAlert:
        """Resolve a fraud alert
        
        Args:
            db: Database session
            alert_id: Fraud alert ID
            resolved_by: ID of user resolving the alert
            resolution_notes: Notes about the resolution
            is_false_positive: Whether this was a false positive
            
        Returns:
            Updated FraudAlert
            
        Raises:
            HTTPException: If alert not found
        """
        alert = db.query(FraudAlert).filter(FraudAlert.id == alert_id).first()
        
        if not alert:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fraud alert not found"
            )
        
        alert.status = FraudAlertStatus.FALSE_POSITIVE if is_false_positive else FraudAlertStatus.RESOLVED
        alert.resolved_at = datetime.utcnow()
        alert.resolved_by = resolved_by
        alert.resolution_notes = resolution_notes
        
        # Log resolution
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.DATA_ACCESS,
            user_id=resolved_by,
            user_role=AuditUserRole.COMPLIANCE_OFFICER.value,
            resource_type="fraud_alert",
            resource_id=alert_id,
            details={
                "action": "resolve_alert",
                "is_false_positive": is_false_positive,
                "resolution_notes": resolution_notes
            },
            ip_address="unknown"
        )
        db.add(audit_log)
        
        db.commit()
        db.refresh(alert)
        
        logger.info(f"Fraud alert resolved: {alert_id}")
        
        return alert


# Singleton instance
fraud_detection_service = FraudDetectionService()
