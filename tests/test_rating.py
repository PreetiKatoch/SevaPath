"""Tests for rating service and API"""
import pytest
from datetime import date, timedelta
from src.services.rating_service import rating_service
from src.models.ngo import NGO, NGOStatus, CertificateType
from src.models.rating_history import RatingHistory
import uuid


# Rating Calculation Tests

def test_compliance_rating_with_all_certificates(db_session):
    """Test compliance rating with all certificates"""
    # Create NGO with all certificates
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG001",
        pan="ABCDE1234F",
        name="Test NGO",
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543210",
        causes=["education"],
        bank_account={"account_number": "123456"},
        status=NGOStatus.APPROVED,
        compliance_certificates=[
            {
                'type': CertificateType.SECTION_12A.value,
                'number': '12A-001',
                'issue_date': date.today().isoformat(),
                'document_url': 'http://example.com/12a.pdf'
            },
            {
                'type': CertificateType.SECTION_80G.value,
                'number': '80G-001',
                'issue_date': date.today().isoformat(),
                'document_url': 'http://example.com/80g.pdf'
            },
            {
                'type': CertificateType.FCRA.value,
                'number': 'FCRA-001',
                'issue_date': date.today().isoformat(),
                'document_url': 'http://example.com/fcra.pdf'
            }
        ]
    )
    
    rating = rating_service.calculate_compliance_rating(ngo)
    
    # Should have 4 + 4 + 2 + 1 (bonus) = 10.0 (capped at 10)
    assert rating == 10.0


def test_compliance_rating_with_no_certificates(db_session):
    """Test compliance rating with no certificates"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG002",
        pan="ABCDE1234G",
        name="Test NGO 2",
        city="Delhi",
        state="Delhi",
        phone_number="9876543211",
        causes=["health"],
        bank_account={"account_number": "123457"},
        status=NGOStatus.APPROVED,
        compliance_certificates=[]
    )
    
    rating = rating_service.calculate_compliance_rating(ngo)
    
    assert rating == 0.0


def test_legal_history_rating_no_disputes(db_session):
    """Test legal history rating with no disputes"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG004",
        pan="ABCDE1234I",
        name="Test NGO 4",
        city="Chennai",
        state="Tamil Nadu",
        phone_number="9876543213",
        causes=["education"],
        bank_account={"account_number": "123459"},
        status=NGOStatus.APPROVED,
        legal_disputes=[]
    )
    
    rating = rating_service.calculate_legal_history_rating(ngo)
    
    # Perfect rating with no disputes
    assert rating == 10.0


def test_legal_history_rating_with_active_dispute(db_session):
    """Test legal history rating with active dispute (Requirement 1.3)"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG005",
        pan="ABCDE1234J",
        name="Test NGO 5",
        city="Kolkata",
        state="West Bengal",
        phone_number="9876543214",
        causes=["health"],
        bank_account={"account_number": "123460"},
        status=NGOStatus.APPROVED,
        legal_disputes=[
            {
                'case_number': 'CASE-001',
                'description': 'Tax dispute',
                'status': 'active',
                'filed_date': date.today().isoformat()
            }
        ]
    )
    
    rating = rating_service.calculate_legal_history_rating(ngo)
    
    # Should deduct 2 points for active dispute
    assert rating == 8.0


def test_overall_rating_calculation(db_session):
    """Test overall rating calculation (Requirement 1.1, 1.2)"""
    compliance = 8.0
    efficiency = 7.0
    transparency = 6.0
    legal_history = 9.0
    
    overall = rating_service.calculate_overall_rating(
        compliance, efficiency, transparency, legal_history
    )
    
    # Weighted average: 8*0.3 + 7*0.25 + 6*0.25 + 9*0.2 = 2.4 + 1.75 + 1.5 + 1.8 = 7.45
    assert overall == 7.45


# Rating Service Tests

def test_calculate_rating_for_ngo(db_session):
    """Test calculating complete rating for NGO (Requirement 1.1, 1.2)"""
    # Create and save NGO
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG009",
        pan="ABCDE1234N",
        name="Test NGO 9",
        description="Test description",
        city="Jaipur",
        state="Rajasthan",
        phone_number="9876543218",
        causes=["education"],
        bank_account={"account_number": "123464"},
        status=NGOStatus.APPROVED,
        compliance_certificates=[
            {
                'type': CertificateType.SECTION_80G.value,
                'number': '80G-002',
                'issue_date': date.today().isoformat(),
                'document_url': 'http://example.com/80g2.pdf'
            }
        ],
        legal_disputes=[]
    )
    db_session.add(ngo)
    db_session.commit()
    
    # Calculate rating
    ratings = rating_service.calculate_rating(db_session, ngo.id)
    
    # Verify all components are present
    assert 'overall' in ratings
    assert 'compliance' in ratings
    assert 'efficiency' in ratings
    assert 'transparency' in ratings
    assert 'legal_history' in ratings
    
    # Verify ratings are in valid range
    for key, value in ratings.items():
        assert 0.0 <= value <= 10.0


def test_update_ngo_rating(db_session):
    """Test updating NGO rating (Requirement 1.1, 1.2, 1.3)"""
    # Create and save NGO
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG010",
        pan="ABCDE1234O",
        name="Test NGO 10",
        city="Lucknow",
        state="Uttar Pradesh",
        phone_number="9876543219",
        causes=["health"],
        bank_account={"account_number": "123465"},
        status=NGOStatus.APPROVED
    )
    db_session.add(ngo)
    db_session.commit()
    
    # Update rating
    updated_ngo = rating_service.update_ngo_rating(db_session, ngo.id, save_history=True)
    
    # Verify rating was updated
    assert updated_ngo.rating_overall is not None
    assert updated_ngo.rating_compliance is not None
    assert updated_ngo.rating_efficiency is not None
    assert updated_ngo.rating_transparency is not None
    assert updated_ngo.rating_legal_history is not None
    assert updated_ngo.rating_last_updated == date.today()


def test_rating_history_saved(db_session):
    """Test rating history is saved (Requirement 1.4)"""
    # Create and save NGO
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG011",
        pan="ABCDE1234P",
        name="Test NGO 11",
        city="Chandigarh",
        state="Chandigarh",
        phone_number="9876543220",
        causes=["environment"],
        bank_account={"account_number": "123466"},
        status=NGOStatus.APPROVED
    )
    db_session.add(ngo)
    db_session.commit()
    
    # Update rating with history
    rating_service.update_ngo_rating(db_session, ngo.id, save_history=True)
    
    # Check history was saved
    history = rating_service.get_rating_history(db_session, ngo.id)
    
    assert len(history) > 0
    assert history[0].ngo_id == ngo.id
    assert history[0].calculated_at == date.today()


def test_get_rating_methodology(db_session):
    """Test getting rating methodology (Requirement 1.4)"""
    methodology = rating_service.get_rating_methodology()
    
    assert 'description' in methodology
    assert 'components' in methodology
    assert 'compliance' in methodology['components']
    assert 'efficiency' in methodology['components']
    assert 'transparency' in methodology['components']
    assert 'legal_history' in methodology['components']
    
    # Verify weights are present
    assert methodology['components']['compliance']['weight'] == 0.30
    assert methodology['components']['efficiency']['weight'] == 0.25
    assert methodology['components']['transparency']['weight'] == 0.25
    assert methodology['components']['legal_history']['weight'] == 0.20


def test_verify_certificate_valid(db_session):
    """Test certificate verification - valid certificate (Requirement 1.5)"""
    certificate = {
        'type': CertificateType.SECTION_80G.value,
        'number': '80G-VALID-001',
        'issue_date': date.today(),
        'expiry_date': date.today() + timedelta(days=365),
        'document_url': 'http://example.com/cert.pdf'
    }
    
    result = rating_service.verify_certificate(certificate)
    
    assert result['valid'] is True
    assert result['certificate_type'] == CertificateType.SECTION_80G.value


def test_verify_certificate_expired(db_session):
    """Test certificate verification - expired certificate (Requirement 1.5)"""
    certificate = {
        'type': CertificateType.SECTION_12A.value,
        'number': '12A-EXPIRED-001',
        'issue_date': date.today() - timedelta(days=730),
        'expiry_date': date.today() - timedelta(days=1),
        'document_url': 'http://example.com/expired.pdf'
    }
    
    result = rating_service.verify_certificate(certificate)
    
    assert result['valid'] is False
    assert 'expired' in result['reason'].lower()


def test_schedule_rating_updates(db_session):
    """Test scheduling rating updates (Requirement 1.5)"""
    # Create NGO with old rating
    ngo1 = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG012",
        pan="ABCDE1234Q",
        name="Test NGO 12",
        city="Bhopal",
        state="Madhya Pradesh",
        phone_number="9876543221",
        causes=["education"],
        bank_account={"account_number": "123467"},
        status=NGOStatus.APPROVED,
        rating_last_updated=date.today() - timedelta(days=60)
    )
    
    # Create NGO with recent rating
    ngo2 = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG013",
        pan="ABCDE1234R",
        name="Test NGO 13",
        city="Patna",
        state="Bihar",
        phone_number="9876543222",
        causes=["health"],
        bank_account={"account_number": "123468"},
        status=NGOStatus.APPROVED,
        rating_last_updated=date.today() - timedelta(days=10)
    )
    
    db_session.add_all([ngo1, ngo2])
    db_session.commit()
    
    # Get NGOs needing update (30 days threshold)
    ngo_ids = rating_service.schedule_rating_updates(db_session, days_since_last_update=30)
    
    # Only ngo1 should need update
    assert ngo1.id in ngo_ids
    assert ngo2.id not in ngo_ids


def test_bulk_update_ratings(db_session):
    """Test bulk rating updates (Requirement 1.5)"""
    # Create multiple NGOs
    ngos = []
    for i in range(3):
        ngo = NGO(
            id=str(uuid.uuid4()),
            registration_number=f"REG-BULK-{i}",
            pan=f"ABCDE123{i}S",
            name=f"Bulk Test NGO {i}",
            city="Mumbai",
            state="Maharashtra",
            phone_number=f"987654322{i}",
            causes=["education"],
            bank_account={"account_number": f"12346{i}"},
            status=NGOStatus.APPROVED
        )
        ngos.append(ngo)
    
    db_session.add_all(ngos)
    db_session.commit()
    
    # Bulk update
    ngo_ids = [ngo.id for ngo in ngos]
    result = rating_service.bulk_update_ratings(db_session, ngo_ids=ngo_ids)
    
    assert result['updated_count'] == 3
    assert result['failed_count'] == 0
    
    # Verify all NGOs were updated
    for ngo_id in ngo_ids:
        ngo = db_session.query(NGO).filter(NGO.id == ngo_id).first()
        assert ngo.rating_last_updated == date.today()


# Property-Based Tests

def test_rating_completeness_property(db_session):
    """Property 1: Rating completeness
    For any NGO search result, all four rating categories should be present
    
    Validates: Requirements 1.1
    """
    # Create NGO with ratings
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG-PROP-001",
        pan="ABCDE1234T",
        name="Property Test NGO",
        city="Delhi",
        state="Delhi",
        phone_number="9876543230",
        causes=["education"],
        bank_account={"account_number": "123470"},
        status=NGOStatus.APPROVED
    )
    db_session.add(ngo)
    db_session.commit()
    
    # Update rating
    rating_service.update_ngo_rating(db_session, ngo.id)
    
    # Refresh to get updated values
    db_session.refresh(ngo)
    
    # Verify all rating components are present
    assert ngo.rating_compliance is not None
    assert ngo.rating_efficiency is not None
    assert ngo.rating_legal_history is not None
    assert ngo.rating_transparency is not None
    assert ngo.rating_overall is not None


def test_legal_issues_affect_rating_property(db_session):
    """Property 3: Legal issues affect rating
    For any NGO with past legal issues, the legal history rating should reflect this
    
    Validates: Requirements 1.3
    """
    # Create NGO without disputes
    ngo_clean = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG-PROP-002",
        pan="ABCDE1234U",
        name="Clean NGO",
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543231",
        causes=["health"],
        bank_account={"account_number": "123471"},
        status=NGOStatus.APPROVED,
        legal_disputes=[]
    )
    
    # Create NGO with disputes
    ngo_disputed = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG-PROP-003",
        pan="ABCDE1234V",
        name="Disputed NGO",
        city="Bangalore",
        state="Karnataka",
        phone_number="9876543232",
        causes=["environment"],
        bank_account={"account_number": "123472"},
        status=NGOStatus.APPROVED,
        legal_disputes=[
            {
                'case_number': 'CASE-PROP-001',
                'description': 'Legal issue',
                'status': 'active',
                'filed_date': date.today().isoformat()
            }
        ]
    )
    
    db_session.add_all([ngo_clean, ngo_disputed])
    db_session.commit()
    
    # Calculate ratings
    rating_clean = rating_service.calculate_legal_history_rating(ngo_clean)
    rating_disputed = rating_service.calculate_legal_history_rating(ngo_disputed)
    
    # NGO with legal issues should have lower rating
    assert rating_disputed < rating_clean
