"""Tests for NGO management functionality"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from src.main import app
from src.models.ngo import NGO, NGOStatus
from src.services.ngo_service import ngo_service
from src.schemas.ngo import NGOCreate, BankAccountSchema, CertificateSchema
from datetime import date

client = TestClient(app)


def test_ngo_registration(db_session: Session):
    """Test NGO registration
    
    Requirements: 12.1, 12.2
    """
    # Create NGO registration data
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    certificate = CertificateSchema(
        type="section_80g",
        number="80G/2024/001",
        issue_date=date(2024, 1, 1),
        expiry_date=date(2027, 12, 31),
        document_url="documents/test_ngo/certificate.pdf"
    )
    
    ngo_data = NGOCreate(
        registration_number="REG123456",
        pan="ABCDE1234F",
        name="Test NGO",
        description="A test NGO for education",
        address="123 Test Street",
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543210",
        email="test@testngo.org",
        website="https://testngo.org",
        causes=["education", "health"],
        bank_account=bank_account,
        compliance_certificates=[certificate],
        legal_disputes=[]
    )
    
    # Register NGO
    ngo = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data,
        password="test123"
    )
    
    # Verify NGO was created
    assert ngo is not None
    assert ngo.id is not None
    assert ngo.name == "Test NGO"
    assert ngo.registration_number == "REG123456"
    assert ngo.pan == "ABCDE1234F"
    assert ngo.status == NGOStatus.PENDING
    assert ngo.is_active is True
    assert ngo.password_hash is not None
    assert len(ngo.causes) == 2
    assert "education" in ngo.causes
    
    # Verify bank account details
    assert ngo.bank_account is not None
    assert ngo.bank_account["account_number"] == "1234567890"
    
    # Verify compliance certificates
    assert len(ngo.compliance_certificates) == 1
    assert ngo.compliance_certificates[0]["type"] == "section_80g"


def test_ngo_duplicate_registration(db_session: Session):
    """Test that duplicate NGO registration is prevented
    
    Requirements: 12.2
    """
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    ngo_data = NGOCreate(
        registration_number="REG999999",
        pan="XYZAB9999Z",
        name="Duplicate NGO",
        description="A duplicate test NGO",
        address="456 Test Avenue",
        city="Delhi",
        state="Delhi",
        phone_number="9876543211",
        causes=["education"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    # Register NGO first time
    ngo1 = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data,
        password="test123"
    )
    assert ngo1 is not None
    
    # Try to register with same registration number
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc_info:
        ngo_service.register_ngo(
            db=db_session,
            ngo_data=ngo_data,
            password="test123"
        )
    
    assert exc_info.value.status_code == 400
    assert "already exists" in str(exc_info.value.detail)


def test_ngo_profile_update(db_session: Session):
    """Test NGO profile update
    
    Requirements: 12.1
    """
    # Create an NGO first
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    ngo_data = NGOCreate(
        registration_number="REG777777",
        pan="PQRST7777P",
        name="Update Test NGO",
        description="Original description",
        address="789 Original Street",
        city="Bangalore",
        state="Karnataka",
        phone_number="9876543212",
        causes=["education"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data,
        password="test123"
    )
    
    # Update NGO profile
    from src.schemas.ngo import NGOUpdate
    update_data = NGOUpdate(
        description="Updated description",
        address="789 Updated Street",
        causes=["education", "environment"]
    )
    
    updated_ngo = ngo_service.update_ngo_profile(
        db=db_session,
        ngo_id=ngo.id,
        update_data=update_data,
        user_id=ngo.id
    )
    
    # Verify updates
    assert updated_ngo.description == "Updated description"
    assert updated_ngo.address == "789 Updated Street"
    assert len(updated_ngo.causes) == 2
    assert "environment" in updated_ngo.causes


def test_ngo_verification(db_session: Session):
    """Test NGO verification workflow
    
    Requirements: 12.4, 12.5
    """
    # Create an NGO
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    ngo_data = NGOCreate(
        registration_number="REG555555",
        pan="VWXYZ5555V",
        name="Verification Test NGO",
        description="NGO for verification test",
        address="321 Verify Street",
        city="Chennai",
        state="Tamil Nadu",
        phone_number="9876543213",
        causes=["health"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data,
        password="test123"
    )
    
    assert ngo.status == NGOStatus.PENDING
    assert ngo.verified_at is None
    
    # Verify NGO (approve)
    compliance_officer_id = "officer_123"
    verified_ngo = ngo_service.verify_ngo(
        db=db_session,
        ngo_id=ngo.id,
        compliance_officer_id=compliance_officer_id,
        approved=True,
        notes="All documents verified"
    )
    
    # Check verification status
    assert verified_ngo.status == NGOStatus.APPROVED
    assert verified_ngo.verified_at is not None
    assert verified_ngo.verified_by == compliance_officer_id


def test_ngo_rejection(db_session: Session):
    """Test NGO rejection workflow
    
    Requirements: 12.4, 12.5
    """
    # Create an NGO
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    ngo_data = NGOCreate(
        registration_number="REG444444",
        pan="LMNOP4444L",
        name="Rejection Test NGO",
        description="NGO for rejection test",
        address="654 Reject Street",
        city="Kolkata",
        state="West Bengal",
        phone_number="9876543214",
        causes=["education"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data,
        password="test123"
    )
    
    # Reject NGO
    compliance_officer_id = "officer_456"
    rejected_ngo = ngo_service.verify_ngo(
        db=db_session,
        ngo_id=ngo.id,
        compliance_officer_id=compliance_officer_id,
        approved=False,
        notes="Incomplete documentation"
    )
    
    # Check rejection status
    assert rejected_ngo.status == NGOStatus.REJECTED
    assert rejected_ngo.verified_at is None


def test_get_pending_verifications(db_session: Session):
    """Test getting list of pending NGO verifications
    
    Requirements: 12.4
    """
    # Create multiple NGOs
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    for i in range(3):
        ngo_data = NGOCreate(
            registration_number=f"REG{i}{i}{i}{i}{i}{i}",
            pan=f"ABCDE{i}{i}{i}{i}A",
            name=f"Pending NGO {i}",
            description=f"Pending NGO {i} description",
            address=f"{i} Pending Street",
            city="Mumbai",
            state="Maharashtra",
            phone_number=f"987654321{i}",
            causes=["education"],
            bank_account=bank_account,
            compliance_certificates=[],
            legal_disputes=[]
        )
        
        ngo_service.register_ngo(
            db=db_session,
            ngo_data=ngo_data,
            password="test123"
        )
    
    # Get pending verifications
    pending_ngos = ngo_service.get_pending_verifications(db=db_session)
    
    # Should have at least 3 pending NGOs
    assert len(pending_ngos) >= 3
    
    # All should be in pending status
    for ngo in pending_ngos:
        assert ngo.status == NGOStatus.PENDING


def test_register_payment_identifier(db_session: Session):
    """Test registering payment identifiers for fraud detection
    
    Requirements: 15.4
    """
    # Create an NGO
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    ngo_data = NGOCreate(
        registration_number="REG333333",
        pan="GHIJK3333G",
        name="Payment ID Test NGO",
        description="NGO for payment identifier test",
        address="987 Payment Street",
        city="Pune",
        state="Maharashtra",
        phone_number="9876543215",
        causes=["education"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data,
        password="test123"
    )
    
    # Register QR code
    ngo_service.register_payment_identifier(
        db=db_session,
        ngo_id=ngo.id,
        identifier_type="qr_code",
        identifier_value="QR123456789"
    )
    
    # Register VPA
    ngo_service.register_payment_identifier(
        db=db_session,
        ngo_id=ngo.id,
        identifier_type="vpa",
        identifier_value="testngo@upi"
    )
    
    # Verify identifiers were registered
    db_session.refresh(ngo)
    assert "QR123456789" in ngo.official_qr_codes
    assert "testngo@upi" in ngo.official_vpas



def test_add_dasha_tag(db_session: Session):
    """Test adding dasha tags to NGO
    
    Requirements: 10.1, 10.2
    """
    # Create an NGO
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    ngo_data = NGOCreate(
        registration_number="REG888888",
        pan="DASHA8888D",
        name="Dasha Tag Test NGO",
        description="NGO for dasha tag test",
        address="111 Dasha Street",
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543216",
        causes=["Education", "Child Welfare"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data,
        password="test123"
    )
    
    # Add dasha tag using planetary mapping service
    from src.services.planetary_mapping_service import PlanetaryMappingService
    
    planetary_mapping_service = PlanetaryMappingService(db_session)
    
    tag = planetary_mapping_service.tag_ngo_with_dasha(
        ngo_id=ngo.id,
        planet="Jupiter",
        remedy_types=["Food Grains", "Education Materials"]
    )
    
    # Verify tag was created
    assert tag is not None
    assert tag.ngo_id == ngo.id
    assert tag.planet == "Jupiter"
    assert "Food Grains" in tag.remedy_types
    assert "Education Materials" in tag.remedy_types
    
    # Verify we can retrieve the tag
    from src.models.ngo_dasha_tag import NGODashaTag
    retrieved_tags = db_session.query(NGODashaTag).filter(
        NGODashaTag.ngo_id == ngo.id
    ).all()
    
    assert len(retrieved_tags) == 1
    assert retrieved_tags[0].planet == "Jupiter"


def test_get_dasha_tags(db_session: Session):
    """Test retrieving dasha tags for an NGO
    
    Requirements: 10.3
    """
    # Create an NGO
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    ngo_data = NGOCreate(
        registration_number="REG999999",
        pan="DASHA9999D",
        name="Multi Dasha Tag NGO",
        description="NGO with multiple dasha tags",
        address="222 Multi Street",
        city="Delhi",
        state="Delhi",
        phone_number="9876543217",
        causes=["Healthcare", "Education"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data,
        password="test123"
    )
    
    # Add multiple dasha tags
    from src.services.planetary_mapping_service import PlanetaryMappingService
    
    planetary_mapping_service = PlanetaryMappingService(db_session)
    
    tag1 = planetary_mapping_service.tag_ngo_with_dasha(
        ngo_id=ngo.id,
        planet="Jupiter",
        remedy_types=["Education Materials"]
    )
    
    tag2 = planetary_mapping_service.tag_ngo_with_dasha(
        ngo_id=ngo.id,
        planet="Moon",
        remedy_types=["Healthcare", "Medical Supplies"]
    )
    
    # Retrieve all tags
    from src.models.ngo_dasha_tag import NGODashaTag
    tags = db_session.query(NGODashaTag).filter(
        NGODashaTag.ngo_id == ngo.id
    ).all()
    
    assert len(tags) == 2
    planets = [tag.planet for tag in tags]
    assert "Jupiter" in planets
    assert "Moon" in planets


def test_search_ngos_by_dasha_planet(db_session: Session):
    """Test searching NGOs by dasha planet tag
    
    Requirements: 10.4, 11.3
    """
    # Create NGOs with different dasha tags
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    # NGO 1 with Jupiter tag
    ngo_data1 = NGOCreate(
        registration_number="REGJUP001",
        pan="JUPNG0001J",
        name="Jupiter NGO",
        description="NGO tagged with Jupiter",
        address="333 Jupiter Street",
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543218",
        causes=["Education"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo1 = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data1,
        password="test123"
    )
    
    # Approve NGO1
    ngo_service.verify_ngo(
        db=db_session,
        ngo_id=ngo1.id,
        compliance_officer_id="officer_123",
        approved=True
    )
    
    # NGO 2 with Venus tag
    ngo_data2 = NGOCreate(
        registration_number="REGVEN001",
        pan="VENNG0001V",
        name="Venus NGO",
        description="NGO tagged with Venus",
        address="444 Venus Street",
        city="Delhi",
        state="Delhi",
        phone_number="9876543219",
        causes=["Arts"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo2 = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data2,
        password="test123"
    )
    
    # Approve NGO2
    ngo_service.verify_ngo(
        db=db_session,
        ngo_id=ngo2.id,
        compliance_officer_id="officer_123",
        approved=True
    )
    
    # Add dasha tags
    from src.services.planetary_mapping_service import PlanetaryMappingService
    
    planetary_mapping_service = PlanetaryMappingService(db_session)
    
    planetary_mapping_service.tag_ngo_with_dasha(
        ngo_id=ngo1.id,
        planet="Jupiter",
        remedy_types=["Education Materials"]
    )
    
    planetary_mapping_service.tag_ngo_with_dasha(
        ngo_id=ngo2.id,
        planet="Venus",
        remedy_types=["Arts Materials"]
    )
    
    # Search for NGOs with Jupiter tag
    from src.services.search_service import search_service
    from src.schemas.search import SearchQuery
    
    query = SearchQuery(
        dasha_planet="Jupiter",
        limit=20,
        offset=0
    )
    
    results, total = search_service.search_ngos(db_session, query)
    
    # Should find only NGO1
    assert total >= 1
    ngo_ids = [result.id for result in results]
    assert ngo1.id in ngo_ids
    # NGO2 should not be in results since it doesn't have Jupiter tag
    assert ngo2.id not in ngo_ids


def test_search_ngos_with_has_dasha_tags_filter(db_session: Session):
    """Test filtering NGOs by presence of dasha tags
    
    Requirements: 10.4, 11.3
    """
    # Create NGO with dasha tag
    bank_account = BankAccountSchema(
        account_number="1234567890",
        ifsc_code="SBIN0001234",
        bank_name="State Bank of India",
        branch_name="Main Branch",
        account_holder_name="Test NGO"
    )
    
    ngo_data_with_tag = NGOCreate(
        registration_number="REGTAG001",
        pan="TAGNG0001T",
        name="NGO With Tag",
        description="NGO with dasha tag",
        address="555 Tag Street",
        city="Mumbai",
        state="Maharashtra",
        phone_number="9876543220",
        causes=["Education"],
        bank_account=bank_account,
        compliance_certificates=[],
        legal_disputes=[]
    )
    
    ngo_with_tag = ngo_service.register_ngo(
        db=db_session,
        ngo_data=ngo_data_with_tag,
        password="test123"
    )
    
    # Approve NGO
    ngo_service.verify_ngo(
        db=db_session,
        ngo_id=ngo_with_tag.id,
        compliance_officer_id="officer_123",
        approved=True
    )
    
    # Add dasha tag
    from src.services.planetary_mapping_service import PlanetaryMappingService
    
    planetary_mapping_service = PlanetaryMappingService(db_session)
    
    planetary_mapping_service.tag_ngo_with_dasha(
        ngo_id=ngo_with_tag.id,
        planet="Mars",
        remedy_types=["Emergency Relief"]
    )
    
    # Search for NGOs with dasha tags
    from src.services.search_service import search_service
    from src.schemas.search import SearchQuery
    
    query = SearchQuery(
        has_dasha_tags=True,
        limit=20,
        offset=0
    )
    
    results, total = search_service.search_ngos(db_session, query)
    
    # Should find at least the NGO we created
    assert total >= 1
    ngo_ids = [result.id for result in results]
    assert ngo_with_tag.id in ngo_ids
