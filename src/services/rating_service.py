"""Rating service for NGO rating calculation and management"""
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta
from src.models.ngo import NGO, CertificateType
from src.models.rating_history import RatingHistory
from src.models.audit_log import AuditLog, ActionType
from src.models.role import UserRole
import uuid
import logging

logger = logging.getLogger(__name__)


class RatingService:
    """Service for NGO rating calculation and management
    
    Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
    """
    
    # Rating weights for overall calculation
    COMPLIANCE_WEIGHT = 0.30
    EFFICIENCY_WEIGHT = 0.25
    TRANSPARENCY_WEIGHT = 0.25
    LEGAL_HISTORY_WEIGHT = 0.20
    
    @staticmethod
    def calculate_compliance_rating(
        ngo: NGO,
        certificates: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """Calculate compliance rating based on certificates
        
        Args:
            ngo: NGO instance
            certificates: Optional list of certificates (uses ngo.compliance_certificates if None)
            
        Returns:
            Compliance rating (0.0 to 10.0)
            
        Requirements: 1.1, 1.2
        """
        if certificates is None:
            certificates = ngo.compliance_certificates or []
        
        if not certificates:
            return 0.0
        
        rating = 0.0
        max_rating = 10.0
        
        # Check for Section 12A certificate (4 points)
        has_12a = any(
            cert.get('type') == CertificateType.SECTION_12A.value
            for cert in certificates
        )
        if has_12a:
            rating += 4.0
        
        # Check for Section 80G certificate (4 points)
        has_80g = any(
            cert.get('type') == CertificateType.SECTION_80G.value
            for cert in certificates
        )
        if has_80g:
            rating += 4.0
        
        # Check for FCRA certificate (2 points)
        has_fcra = any(
            cert.get('type') == CertificateType.FCRA.value
            for cert in certificates
        )
        if has_fcra:
            rating += 2.0
        
        # Check for certificate validity (bonus points)
        valid_certs = 0
        for cert in certificates:
            expiry_date = cert.get('expiry_date')
            if expiry_date:
                # Parse date if it's a string
                if isinstance(expiry_date, str):
                    try:
                        expiry_date = datetime.fromisoformat(expiry_date).date()
                    except (ValueError, AttributeError):
                        continue
                elif isinstance(expiry_date, datetime):
                    expiry_date = expiry_date.date()
                
                if expiry_date > date.today():
                    valid_certs += 1
            else:
                # No expiry date means perpetual validity
                valid_certs += 1
        
        # Bonus for having all valid certificates (up to 1 point)
        if certificates and valid_certs == len(certificates):
            rating = min(rating + 1.0, max_rating)
        
        return min(rating, max_rating)
    
    @staticmethod
    def calculate_efficiency_rating(
        ngo: NGO,
        metrics: Optional[Dict[str, Any]] = None
    ) -> float:
        """Calculate efficiency rating based on operational metrics
        
        Args:
            ngo: NGO instance
            metrics: Optional efficiency metrics (donation processing, fund utilization, etc.)
            
        Returns:
            Efficiency rating (0.0 to 10.0)
            
        Requirements: 1.1, 1.2
        
        Note: This is a placeholder implementation. In production, this would analyze:
        - Donation processing time
        - Fund utilization ratio
        - Administrative overhead percentage
        - Program effectiveness metrics
        """
        if metrics is None:
            metrics = {}
        
        # Default rating for new NGOs
        base_rating = 5.0
        
        # Adjust based on metrics if provided
        fund_utilization = metrics.get('fund_utilization_ratio', 0.7)  # 70% default
        admin_overhead = metrics.get('admin_overhead_ratio', 0.2)  # 20% default
        
        # Higher fund utilization = better rating (up to 5 points)
        utilization_score = fund_utilization * 5.0
        
        # Lower admin overhead = better rating (up to 5 points)
        overhead_score = (1.0 - admin_overhead) * 5.0
        
        rating = (utilization_score + overhead_score) / 2.0
        
        return min(max(rating, 0.0), 10.0)
    
    @staticmethod
    def calculate_transparency_rating(
        ngo: NGO,
        disclosures: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """Calculate transparency rating based on public disclosures
        
        Args:
            ngo: NGO instance
            disclosures: Optional list of public disclosures
            
        Returns:
            Transparency rating (0.0 to 10.0)
            
        Requirements: 1.1, 1.2
        
        Note: This is a placeholder implementation. In production, this would analyze:
        - Annual report publication
        - Financial statement disclosure
        - Impact report availability
        - Donor communication frequency
        """
        if disclosures is None:
            disclosures = []
        
        rating = 5.0  # Base rating
        
        # Check if NGO has website (1 point)
        if ngo.website:
            rating += 1.0
        
        # Check if NGO has description (1 point)
        if ngo.description and len(ngo.description) > 100:
            rating += 1.0
        
        # Check if NGO has multiple causes (shows breadth of work) (1 point)
        if ngo.causes and len(ngo.causes) >= 2:
            rating += 1.0
        
        # Bonus for disclosures (up to 2 points)
        if disclosures:
            rating += min(len(disclosures) * 0.5, 2.0)
        
        return min(rating, 10.0)
    
    @staticmethod
    def calculate_legal_history_rating(
        ngo: NGO,
        disputes: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """Calculate legal history rating based on disputes and legal issues
        
        Args:
            ngo: NGO instance
            disputes: Optional list of legal disputes (uses ngo.legal_disputes if None)
            
        Returns:
            Legal history rating (0.0 to 10.0)
            
        Requirements: 1.1, 1.2, 1.3
        """
        if disputes is None:
            disputes = ngo.legal_disputes or []
        
        # Start with perfect rating
        rating = 10.0
        
        if not disputes:
            return rating
        
        # Deduct points for each dispute
        for dispute in disputes:
            dispute_status = dispute.get('status', '').lower()
            
            # Active/pending disputes have higher penalty
            if dispute_status in ['active', 'pending', 'ongoing']:
                rating -= 2.0
            # Resolved disputes have lower penalty
            elif dispute_status in ['resolved', 'settled', 'dismissed']:
                rating -= 0.5
            # Lost cases have highest penalty
            elif dispute_status in ['lost', 'convicted']:
                rating -= 3.0
            else:
                # Unknown status, moderate penalty
                rating -= 1.0
        
        return max(rating, 0.0)
    
    @staticmethod
    def calculate_overall_rating(
        compliance: float,
        efficiency: float,
        transparency: float,
        legal_history: float
    ) -> float:
        """Calculate overall rating from component ratings
        
        Args:
            compliance: Compliance rating
            efficiency: Efficiency rating
            transparency: Transparency rating
            legal_history: Legal history rating
            
        Returns:
            Overall rating (0.0 to 10.0)
            
        Requirements: 1.1, 1.2
        """
        overall = (
            compliance * RatingService.COMPLIANCE_WEIGHT +
            efficiency * RatingService.EFFICIENCY_WEIGHT +
            transparency * RatingService.TRANSPARENCY_WEIGHT +
            legal_history * RatingService.LEGAL_HISTORY_WEIGHT
        )
        
        return round(overall, 2)
    
    @staticmethod
    def calculate_rating(
        db: Session,
        ngo_id: str,
        metrics: Optional[Dict[str, Any]] = None,
        disclosures: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, float]:
        """Calculate complete rating for an NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            metrics: Optional efficiency metrics
            disclosures: Optional transparency disclosures
            
        Returns:
            Dictionary with all rating components
            
        Raises:
            ValueError: If NGO not found
            
        Requirements: 1.1, 1.2, 1.3
        """
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        
        if not ngo:
            raise ValueError(f"NGO not found: {ngo_id}")
        
        # Calculate component ratings
        compliance = RatingService.calculate_compliance_rating(ngo)
        efficiency = RatingService.calculate_efficiency_rating(ngo, metrics)
        transparency = RatingService.calculate_transparency_rating(ngo, disclosures)
        legal_history = RatingService.calculate_legal_history_rating(ngo)
        
        # Calculate overall rating
        overall = RatingService.calculate_overall_rating(
            compliance, efficiency, transparency, legal_history
        )
        
        return {
            'overall': overall,
            'compliance': round(compliance, 2),
            'efficiency': round(efficiency, 2),
            'transparency': round(transparency, 2),
            'legal_history': round(legal_history, 2)
        }
    
    @staticmethod
    def update_ngo_rating(
        db: Session,
        ngo_id: str,
        metrics: Optional[Dict[str, Any]] = None,
        disclosures: Optional[List[Dict[str, Any]]] = None,
        save_history: bool = True
    ) -> NGO:
        """Update NGO rating and optionally save to history
        
        Args:
            db: Database session
            ngo_id: NGO ID
            metrics: Optional efficiency metrics
            disclosures: Optional transparency disclosures
            save_history: Whether to save rating to history
            
        Returns:
            Updated NGO instance
            
        Raises:
            ValueError: If NGO not found
            
        Requirements: 1.1, 1.2, 1.3, 1.4
        """
        ngo = db.query(NGO).filter(NGO.id == ngo_id).first()
        
        if not ngo:
            raise ValueError(f"NGO not found: {ngo_id}")
        
        # Calculate new ratings
        ratings = RatingService.calculate_rating(db, ngo_id, metrics, disclosures)
        
        # Save to history if requested
        if save_history:
            history = RatingHistory(
                id=str(uuid.uuid4()),
                ngo_id=ngo_id,
                overall=ratings['overall'],
                compliance=ratings['compliance'],
                efficiency=ratings['efficiency'],
                transparency=ratings['transparency'],
                legal_history=ratings['legal_history'],
                calculated_at=date.today(),
                calculation_metadata={
                    'has_metrics': metrics is not None,
                    'has_disclosures': disclosures is not None,
                    'certificate_count': len(ngo.compliance_certificates or []),
                    'dispute_count': len(ngo.legal_disputes or [])
                }
            )
            db.add(history)
        
        # Update NGO ratings
        ngo.rating_overall = ratings['overall']
        ngo.rating_compliance = ratings['compliance']
        ngo.rating_efficiency = ratings['efficiency']
        ngo.rating_transparency = ratings['transparency']
        ngo.rating_legal_history = ratings['legal_history']
        ngo.rating_last_updated = date.today()
        
        db.commit()
        db.refresh(ngo)
        
        logger.info(f"Rating updated for NGO {ngo_id}: overall={ratings['overall']}")
        
        return ngo
    
    @staticmethod
    def get_rating_history(
        db: Session,
        ngo_id: str,
        limit: int = 10
    ) -> List[RatingHistory]:
        """Get rating history for an NGO
        
        Args:
            db: Database session
            ngo_id: NGO ID
            limit: Maximum number of history records to return
            
        Returns:
            List of rating history records
            
        Requirements: 1.4
        """
        return db.query(RatingHistory).filter(
            RatingHistory.ngo_id == ngo_id
        ).order_by(
            RatingHistory.calculated_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def get_rating_methodology() -> Dict[str, Any]:
        """Get rating methodology information
        
        Returns:
            Dictionary describing rating methodology
            
        Requirements: 1.4
        """
        return {
            'description': 'NGO ratings are calculated based on four key factors',
            'components': {
                'compliance': {
                    'weight': RatingService.COMPLIANCE_WEIGHT,
                    'description': 'Based on valid compliance certificates (Section 12A, 80G, FCRA)',
                    'max_score': 10.0,
                    'factors': [
                        'Section 12A certificate (4 points)',
                        'Section 80G certificate (4 points)',
                        'FCRA certificate (2 points)',
                        'Certificate validity bonus (up to 1 point)'
                    ]
                },
                'efficiency': {
                    'weight': RatingService.EFFICIENCY_WEIGHT,
                    'description': 'Based on fund utilization and administrative overhead',
                    'max_score': 10.0,
                    'factors': [
                        'Fund utilization ratio',
                        'Administrative overhead ratio',
                        'Program effectiveness metrics'
                    ]
                },
                'transparency': {
                    'weight': RatingService.TRANSPARENCY_WEIGHT,
                    'description': 'Based on public disclosures and information availability',
                    'max_score': 10.0,
                    'factors': [
                        'Website availability',
                        'Detailed description',
                        'Multiple cause areas',
                        'Public disclosures'
                    ]
                },
                'legal_history': {
                    'weight': RatingService.LEGAL_HISTORY_WEIGHT,
                    'description': 'Based on legal disputes and compliance issues',
                    'max_score': 10.0,
                    'factors': [
                        'Active disputes (-2 points each)',
                        'Resolved disputes (-0.5 points each)',
                        'Lost cases (-3 points each)'
                    ]
                }
            },
            'overall_calculation': 'Weighted average of all components',
            'update_frequency': 'Ratings are recalculated periodically and when NGO information changes'
        }
    
    @staticmethod
    def verify_certificate(
        certificate: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Verify a compliance certificate
        
        Args:
            certificate: Certificate data
            
        Returns:
            Verification result with status and details
            
        Requirements: 1.5
        
        Note: This is a placeholder implementation. In production, this would:
        - Validate certificate number format
        - Check against government databases
        - Verify issuing authority
        - Confirm certificate authenticity
        """
        cert_type = certificate.get('type')
        cert_number = certificate.get('number')
        expiry_date = certificate.get('expiry_date')
        
        if not cert_type or not cert_number:
            return {
                'valid': False,
                'reason': 'Missing certificate type or number'
            }
        
        # Check expiry date if present
        if expiry_date:
            if isinstance(expiry_date, str):
                try:
                    expiry_date = datetime.fromisoformat(expiry_date).date()
                except (ValueError, AttributeError):
                    return {
                        'valid': False,
                        'reason': 'Invalid expiry date format'
                    }
            elif isinstance(expiry_date, datetime):
                expiry_date = expiry_date.date()
            
            if expiry_date < date.today():
                return {
                    'valid': False,
                    'reason': 'Certificate has expired',
                    'expiry_date': expiry_date.isoformat()
                }
        
        # Basic format validation
        if cert_type == CertificateType.SECTION_12A.value:
            # Section 12A format validation (placeholder)
            if len(cert_number) < 5:
                return {
                    'valid': False,
                    'reason': 'Invalid Section 12A certificate number format'
                }
        elif cert_type == CertificateType.SECTION_80G.value:
            # Section 80G format validation (placeholder)
            if len(cert_number) < 5:
                return {
                    'valid': False,
                    'reason': 'Invalid Section 80G certificate number format'
                }
        
        # If all checks pass
        return {
            'valid': True,
            'certificate_type': cert_type,
            'certificate_number': cert_number,
            'verified_at': datetime.now().isoformat()
        }
    
    @staticmethod
    def schedule_rating_updates(
        db: Session,
        days_since_last_update: int = 30
    ) -> List[str]:
        """Get list of NGO IDs that need rating updates
        
        Args:
            db: Database session
            days_since_last_update: Number of days since last update to trigger recalculation
            
        Returns:
            List of NGO IDs that need rating updates
            
        Requirements: 1.5
        """
        cutoff_date = date.today() - timedelta(days=days_since_last_update)
        
        ngos = db.query(NGO).filter(
            (NGO.rating_last_updated == None) |
            (NGO.rating_last_updated < cutoff_date)
        ).filter(
            NGO.status == 'approved'
        ).all()
        
        return [ngo.id for ngo in ngos]
    
    @staticmethod
    def bulk_update_ratings(
        db: Session,
        ngo_ids: Optional[List[str]] = None,
        days_since_last_update: int = 30
    ) -> Dict[str, Any]:
        """Bulk update ratings for multiple NGOs
        
        Args:
            db: Database session
            ngo_ids: Optional list of specific NGO IDs to update
            days_since_last_update: If ngo_ids not provided, update NGOs not updated in this many days
            
        Returns:
            Summary of updates performed
            
        Requirements: 1.5
        """
        if ngo_ids is None:
            ngo_ids = RatingService.schedule_rating_updates(db, days_since_last_update)
        
        updated_count = 0
        failed_count = 0
        errors = []
        
        for ngo_id in ngo_ids:
            try:
                RatingService.update_ngo_rating(db, ngo_id, save_history=True)
                updated_count += 1
            except Exception as e:
                failed_count += 1
                errors.append({
                    'ngo_id': ngo_id,
                    'error': str(e)
                })
                logger.error(f"Failed to update rating for NGO {ngo_id}: {e}")
        
        logger.info(f"Bulk rating update completed: {updated_count} updated, {failed_count} failed")
        
        return {
            'updated_count': updated_count,
            'failed_count': failed_count,
            'errors': errors
        }


# Singleton instance
rating_service = RatingService()
