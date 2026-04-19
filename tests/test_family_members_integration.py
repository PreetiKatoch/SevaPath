"""Integration tests for Family Members Management backend foundation"""
import pytest
from datetime import date, time, datetime
from src.models.family_member import FamilyMember, RelationshipType
from src.schemas.family_member import FamilyMemberCreate, FamilyMemberUpdate
from src.services.family_member_service import FamilyMemberService
from src.models.donor import Donor
from src.models.role import UserRole
import uuid


@pytest.fixture
def test_donor(db_session):
    """Create a test donor"""
    from src.models.donor import LanguageEnum
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="123 Test Street",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True,
        share_contact_with_ngos=False,
        share_contact_with_third_parties=False,
        allow_marketing_communications=False,
        preferred_language=LanguageEnum.ENGLISH
    )
    # Set encrypted fields
    donor.email = f"test_donor_{uuid.uuid4().hex[:8]}@example.com"
    donor.phone_number = "+1234567890"
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    
    db_session.add(donor)
    db_session.commit()
    db_session.refresh(donor)
    return donor


@pytest.fixture
def family_member_service(db_session):
    """Create family member service instance"""
    return FamilyMemberService(db_session)


class TestFamilyMemberBackendFoundation:
    """Test suite for backend foundation (Tasks 1-4)"""
    
    def test_create_family_member_with_encryption(self, db_session, test_donor, family_member_service):
        """Test Task 1-3: Create family member with encrypted PII"""
        # Arrange
        family_member_data = FamilyMemberCreate(
            name="John Doe Jr",
            relationship_type=RelationshipType.CHILD,
            birth_date=date(2010, 5, 15),
            birth_time=time(14, 30, 0),
            birth_place="New York, USA"
        )
        
        # Act
        family_member = family_member_service.create_family_member(
            donor_id=test_donor.id,
            family_member_data=family_member_data
        )
        
        # Assert
        assert family_member.id is not None
        assert family_member.donor_id == test_donor.id
        assert family_member.name == "John Doe Jr"  # Decrypted
        assert family_member.relationship_type == RelationshipType.CHILD
        assert family_member.birth_date == date(2010, 5, 15)
        assert family_member.birth_time == time(14, 30, 0)
        assert family_member.birth_place == "New York, USA"
        
        # Verify encryption - encrypted fields should not match plaintext
        assert family_member.encrypted_name != "John Doe Jr"
        assert family_member.encrypted_birth_date != "2010-05-15"
        assert family_member.encrypted_birth_time != "14:30:00"
        assert family_member.encrypted_birth_place != "New York, USA"
    
    def test_list_family_members_with_ownership(self, db_session, test_donor, family_member_service):
        """Test Task 2: List family members with ownership filtering"""
        # Arrange - Create multiple family members
        for i, rel_type in enumerate([RelationshipType.CHILD, RelationshipType.SPOUSE]):
            family_member_data = FamilyMemberCreate(
                name=f"Family Member {i}",
                relationship_type=rel_type,
                birth_date=date(2000 + i, 1, 1),
                birth_time=time(12, 0, 0),
                birth_place="Test City"
            )
            family_member_service.create_family_member(
                donor_id=test_donor.id,
                family_member_data=family_member_data
            )
        
        # Act
        family_members = family_member_service.get_family_members(donor_id=test_donor.id)
        
        # Assert
        assert len(family_members) == 2
        assert all(fm.donor_id == test_donor.id for fm in family_members)
        assert all(fm.deleted_at is None for fm in family_members)
    
    def test_get_family_member_by_id_with_ownership_check(self, db_session, test_donor, family_member_service):
        """Test Task 2: Get family member with ownership verification"""
        # Arrange
        family_member_data = FamilyMemberCreate(
            name="Test Child",
            relationship_type=RelationshipType.CHILD,
            birth_date=date(2015, 3, 20),
            birth_time=time(10, 15, 0),
            birth_place="Los Angeles, USA"
        )
        created_fm = family_member_service.create_family_member(
            donor_id=test_donor.id,
            family_member_data=family_member_data
        )
        
        # Act
        retrieved_fm = family_member_service.get_family_member_by_id(
            family_member_id=created_fm.id,
            donor_id=test_donor.id
        )
        
        # Assert
        assert retrieved_fm is not None
        assert retrieved_fm.id == created_fm.id
        assert retrieved_fm.name == "Test Child"
    
    def test_ownership_check_prevents_unauthorized_access(self, db_session, test_donor, family_member_service):
        """Test Task 2: Ownership check prevents access to other donor's family members"""
        # Arrange
        family_member_data = FamilyMemberCreate(
            name="Test Child",
            relationship_type=RelationshipType.CHILD,
            birth_date=date(2015, 3, 20),
            birth_time=time(10, 15, 0),
            birth_place="Los Angeles, USA"
        )
        created_fm = family_member_service.create_family_member(
            donor_id=test_donor.id,
            family_member_data=family_member_data
        )
        
        # Act & Assert - Try to access with wrong donor_id
        with pytest.raises(PermissionError, match="Family member does not belong to this donor"):
            family_member_service.get_family_member_by_id(
                family_member_id=created_fm.id,
                donor_id=str(uuid.uuid4())  # Different donor
            )
    
    def test_update_family_member(self, db_session, test_donor, family_member_service):
        """Test Task 3: Update family member"""
        # Arrange
        family_member_data = FamilyMemberCreate(
            name="Original Name",
            relationship_type=RelationshipType.CHILD,
            birth_date=date(2010, 1, 1),
            birth_time=time(12, 0, 0),
            birth_place="Original City"
        )
        created_fm = family_member_service.create_family_member(
            donor_id=test_donor.id,
            family_member_data=family_member_data
        )
        
        # Act
        update_data = FamilyMemberUpdate(
            name="Updated Name",
            relationship_type=RelationshipType.SIBLING
        )
        updated_fm = family_member_service.update_family_member(
            family_member_id=created_fm.id,
            donor_id=test_donor.id,
            update_data=update_data
        )
        
        # Assert
        assert updated_fm.name == "Updated Name"
        assert updated_fm.relationship_type == RelationshipType.SIBLING
        assert updated_fm.birth_date == date(2010, 1, 1)  # Unchanged
    
    def test_soft_delete_family_member(self, db_session, test_donor, family_member_service):
        """Test Task 4: Soft delete family member"""
        # Arrange
        family_member_data = FamilyMemberCreate(
            name="To Be Deleted",
            relationship_type=RelationshipType.CHILD,
            birth_date=date(2010, 1, 1),
            birth_time=time(12, 0, 0),
            birth_place="Test City"
        )
        created_fm = family_member_service.create_family_member(
            donor_id=test_donor.id,
            family_member_data=family_member_data
        )
        
        # Act
        family_member_service.delete_family_member(
            family_member_id=created_fm.id,
            donor_id=test_donor.id
        )
        
        # Assert - Should not appear in normal queries
        family_members = family_member_service.get_family_members(donor_id=test_donor.id)
        assert len(family_members) == 0
        
        # But should still exist in database with deleted_at set
        db_session.refresh(created_fm)
        assert created_fm.deleted_at is not None
        assert created_fm.is_deleted() is True
        
        # Encrypted data should still be preserved
        assert created_fm.encrypted_name is not None
        assert created_fm.name == "To Be Deleted"  # Can still decrypt
    
    def test_api_endpoint_create(self, client, test_donor, auth_headers):
        """Test Task 4: API endpoint for creating family member"""
        # Arrange
        payload = {
            "name": "API Test Child",
            "relationship_type": "Child",
            "birth_date": "2012-06-15",
            "birth_time": "08:30:00",
            "birth_place": "Chicago, USA"
        }
        
        # Act
        response = client.post(
            "/api/family-members",
            json=payload,
            headers=auth_headers(test_donor)
        )
        
        # Assert
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "API Test Child"
        assert data["relationship_type"] == "Child"
        assert "id" in data
    
    def test_api_endpoint_list(self, client, test_donor, auth_headers, family_member_service):
        """Test Task 4: API endpoint for listing family members"""
        # Arrange - Create test data
        for i in range(3):
            family_member_data = FamilyMemberCreate(
                name=f"Child {i}",
                relationship_type=RelationshipType.CHILD,
                birth_date=date(2010 + i, 1, 1),
                birth_time=time(12, 0, 0),
                birth_place="Test City"
            )
            family_member_service.create_family_member(
                donor_id=test_donor.id,
                family_member_data=family_member_data
            )
        
        # Act
        response = client.get(
            "/api/family-members",
            headers=auth_headers(test_donor)
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "family_members" in data
        assert data["total_count"] == 3
        assert len(data["family_members"]) == 3
    
    def test_validation_birth_date_not_in_future(self, client, test_donor, auth_headers):
        """Test Task 4: Validation prevents future birth dates"""
        # Arrange
        future_date = date.today().replace(year=date.today().year + 1)
        payload = {
            "name": "Future Child",
            "relationship_type": "Child",
            "birth_date": future_date.isoformat(),
            "birth_time": "12:00:00",
            "birth_place": "Test City"
        }
        
        # Act
        response = client.post(
            "/api/family-members",
            json=payload,
            headers=auth_headers(test_donor)
        )
        
        # Assert
        assert response.status_code == 422  # Validation error
        assert "future" in response.text.lower()
