"""
End-to-End Tests for Family Members Management Feature

This test suite covers the complete family member flow from creation to donation,
testing all integration points and user journeys.

Requirements tested:
- 1.1, 2.1, 3.1, 4.1: Family member CRUD operations
- 7.1, 8.1: Donation attribution and history
- 9.1: Beneficiary selection
- 12.1, 13.1: UI screens and navigation
- 16.1-16.6: Complete E2E flows
"""
import pytest
from datetime import date, time, datetime
from src.models.family_member import FamilyMember, RelationshipType
from src.models.donor import Donor
from src.models.ngo import NGO, NGOStatus
from src.models.remedy import Remedy
from src.schemas.family_member import FamilyMemberCreate, FamilyMemberUpdate
from src.services.family_member_service import FamilyMemberService
import uuid


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def test_donor(db_session):
    """Create a test donor for E2E tests"""
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    donor = Donor(
        id=str(uuid.uuid4()),
        name="E2E Test Donor",
        address="123 Test Street",
        password_hash=pwd_context.hash("TestPassword123!"),
        is_active=True,
        is_verified=True
    )
    # Set encrypted fields
    donor.email = f"e2e_donor_{uuid.uuid4().hex[:8]}@example.com"
    donor.phone_number = "+1234567890"
    donor.pan = "TESTE1234F"
    donor.aadhaar = "123456789012"
    
    db_session.add(donor)
    db_session.commit()
    db_session.refresh(donor)
    return donor


@pytest.fixture
def auth_headers(test_donor):
    """Generate JWT token for test donor"""
    from src.middleware.auth import create_access_token
    token = create_access_token(
        user_id=test_donor.id,
        role="donor"
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_ngo(db_session):
    """Create a test NGO for donation tests"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number=f"NGO{uuid.uuid4().hex[:8]}",
        pan="TESTN1234G",
        name="Test NGO for Family Donations",
        description="A test NGO for E2E testing",
        causes=["Children_education"],
        city="Test City",
        state="Test State",
        phone_number="+9876543210",
        email=f"ngo_{uuid.uuid4().hex[:8]}@example.com",
        address="123 NGO Street",
        bank_account={
            "account_number": "1234567890",
            "ifsc": "TEST0001234",
            "bank_name": "Test Bank"
        },
        status=NGOStatus.APPROVED,
        rating_overall=4.5,
        rating_compliance=4.5,
        rating_efficiency=4.5,
        rating_transparency=4.5,
        rating_legal_history=4.5,
        rating_last_updated=date.today(),
        compliance_certificates=[],
        legal_disputes=[],
        official_qr_codes=[],
        official_vpas=[]
    )
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    return ngo


@pytest.fixture
def test_remedy(db_session):
    """Create a test remedy"""
    remedy = Remedy(
        id=str(uuid.uuid4()),
        planet="Jupiter",
        item="Educational materials",
        quantity="1",
        unit="set",
        recipient_type="children",
        base_price_inr=1000,
        priority=1,
        is_active=True
    )
    db_session.add(remedy)
    db_session.commit()
    db_session.refresh(remedy)
    return remedy


# ============================================================================
# E2E Test: Complete Family Member Flow
# Requirements: 1.1, 2.1, 3.1, 4.1, 7.1, 8.1, 9.1, 12.1, 13.1, 16.1-16.6
# ============================================================================

class TestFamilyMemberCompleteFlow:
    """
    Test the complete user journey:
    1. Login (authentication)
    2. Add family member
    3. View family member list
    4. View family member details
    5. Make donation for family member
    6. View donation history filtered by family member
    7. Update family member
    8. Delete family member (soft delete)
    9. Verify donation history preservation
    """
    
    def test_complete_family_member_journey(
        self,
        client,
        db_session,
        test_donor,
        auth_headers,
        test_ngo,
        test_remedy
    ):
        """
        Test complete E2E flow: login → add family member → view details → make donation
        
        Requirements: 16.1, 16.2, 16.3, 16.4, 16.5, 16.6
        """
        
        # ====================================================================
        # Step 1: Create Family Member (Requirement 1.1, 12.1)
        # ====================================================================
        print("\n=== Step 1: Create Family Member ===")
        
        create_payload = {
            "name": "John Doe Jr",
            "relationship_type": "Child",
            "birth_date": "2010-05-15",
            "birth_time": "14:30:00",
            "birth_place": "New York, USA"
        }
        
        create_response = client.post(
            "/api/family-members",
            json=create_payload,
            headers=auth_headers
        )
        
        assert create_response.status_code == 201, f"Failed to create family member: {create_response.text}"
        family_member_data = create_response.json()
        family_member_id = family_member_data["id"]
        
        assert family_member_data["name"] == "John Doe Jr"
        assert family_member_data["relationship_type"] == "Child"
        assert family_member_data["birth_date"] == "2010-05-15"
        
        print(f"✓ Family member created with ID: {family_member_id}")
        
        # ====================================================================
        # Step 2: List Family Members (Requirement 2.1, 12.1)
        # ====================================================================
        print("\n=== Step 2: List Family Members ===")
        
        list_response = client.get(
            "/api/family-members",
            headers=auth_headers
        )
        
        assert list_response.status_code == 200
        list_data = list_response.json()
        
        assert "family_members" in list_data
        assert list_data["total_count"] == 1
        assert len(list_data["family_members"]) == 1
        assert list_data["family_members"][0]["id"] == family_member_id
        assert list_data["family_members"][0]["name"] == "John Doe Jr"
        
        print(f"✓ Family member list retrieved: {list_data['total_count']} member(s)")
        
        # ====================================================================
        # Step 3: Get Family Member Details (Requirement 2.1, 13.1)
        # ====================================================================
        print("\n=== Step 3: Get Family Member Details ===")
        
        detail_response = client.get(
            f"/api/family-members/{family_member_id}",
            headers=auth_headers
        )
        
        assert detail_response.status_code == 200
        detail_data = detail_response.json()
        
        assert detail_data["id"] == family_member_id
        assert detail_data["name"] == "John Doe Jr"
        assert detail_data["relationship_type"] == "Child"
        assert detail_data["birth_place"] == "New York, USA"
        
        print(f"✓ Family member details retrieved for: {detail_data['name']}")
        
        # ====================================================================
        # Step 4: Make Donation for Family Member (Requirement 7.1, 9.1, 16.4)
        # ====================================================================
        print("\n=== Step 4: Make Donation for Family Member ===")
        
        donation_payload = {
            "ngo_id": test_ngo.id,
            "remedy_id": test_remedy.id,
            "amount": 1000,
            "payment_method": "UPI",
            "family_member_id": family_member_id  # Beneficiary selection
        }
        
        donation_response = client.post(
            "/api/donations",
            json=donation_payload,
            headers=auth_headers
        )
        
        assert donation_response.status_code == 201, f"Failed to create donation: {donation_response.text}"
        donation_data = donation_response.json()
        donation_id = donation_data["id"]
        
        # Verify donation is attributed to family member
        assert donation_data["family_member_id"] == family_member_id
        assert donation_data["amount"] == 1000
        
        print(f"✓ Donation created with ID: {donation_id} for family member: {family_member_id}")
        
        # ====================================================================
        # Step 5: Verify Donation Receipt Shows Beneficiary (Requirement 9.1, 16.5)
        # ====================================================================
        print("\n=== Step 5: Verify Donation Receipt ===")
        
        # Get donation details to verify beneficiary information
        donation_detail_response = client.get(
            f"/api/donations/{donation_id}",
            headers=auth_headers
        )
        
        assert donation_detail_response.status_code == 200
        donation_detail = donation_detail_response.json()
        
        # Verify beneficiary information is included
        assert donation_detail["family_member_id"] == family_member_id
        
        print(f"✓ Donation receipt shows correct beneficiary: {family_member_id}")
        
        # ====================================================================
        # Step 6: View Donation History Filtered by Family Member (Requirement 8.1, 16.4)
        # ====================================================================
        print("\n=== Step 6: View Donation History ===")
        
        # Get all donation history
        history_response = client.get(
            "/api/donations/history",
            headers=auth_headers
        )
        
        assert history_response.status_code == 200
        history_data = history_response.json()
        
        # Verify donation appears in history
        assert len(history_data["donations"]) >= 1
        
        # Find our donation
        our_donation = next(
            (d for d in history_data["donations"] if d["id"] == donation_id),
            None
        )
        assert our_donation is not None
        assert our_donation["family_member_id"] == family_member_id
        
        # Filter by family member
        filtered_history_response = client.get(
            f"/api/donations/history?family_member_id={family_member_id}",
            headers=auth_headers
        )
        
        assert filtered_history_response.status_code == 200
        filtered_history = filtered_history_response.json()
        
        # All donations should be for this family member
        for donation in filtered_history["donations"]:
            assert donation["family_member_id"] == family_member_id
        
        print(f"✓ Donation history retrieved and filtered by family member")
        
        # ====================================================================
        # Step 7: Update Family Member (Requirement 3.1)
        # ====================================================================
        print("\n=== Step 7: Update Family Member ===")
        
        update_payload = {
            "name": "John Doe Jr Updated",
            "relationship_type": "Child"
        }
        
        update_response = client.put(
            f"/api/family-members/{family_member_id}",
            json=update_payload,
            headers=auth_headers
        )
        
        assert update_response.status_code == 200
        updated_data = update_response.json()
        
        assert updated_data["name"] == "John Doe Jr Updated"
        assert updated_data["relationship_type"] == "Child"
        
        print(f"✓ Family member updated: {updated_data['name']}")
        
        # ====================================================================
        # Step 8: Soft Delete Family Member (Requirement 4.1, 16.6)
        # ====================================================================
        print("\n=== Step 8: Soft Delete Family Member ===")
        
        delete_response = client.delete(
            f"/api/family-members/{family_member_id}",
            headers=auth_headers
        )
        
        assert delete_response.status_code == 204
        
        print(f"✓ Family member soft-deleted: {family_member_id}")
        
        # ====================================================================
        # Step 9: Verify Family Member Not in List (Requirement 4.1)
        # ====================================================================
        print("\n=== Step 9: Verify Soft Delete ===")
        
        list_after_delete = client.get(
            "/api/family-members",
            headers=auth_headers
        )
        
        assert list_after_delete.status_code == 200
        list_after_data = list_after_delete.json()
        
        # Family member should not appear in list
        assert list_after_data["total_count"] == 0
        assert len(list_after_data["family_members"]) == 0
        
        print(f"✓ Family member removed from list after soft delete")
        
        # ====================================================================
        # Step 10: Verify Donation History Preserved (Requirement 4.1, 8.1, 16.6)
        # ====================================================================
        print("\n=== Step 10: Verify Donation History Preservation ===")
        
        # Donation history should still show the donation with family member name
        history_after_delete = client.get(
            "/api/donations/history",
            headers=auth_headers
        )
        
        assert history_after_delete.status_code == 200
        history_after_data = history_after_delete.json()
        
        # Find our donation - it should still exist
        preserved_donation = next(
            (d for d in history_after_data["donations"] if d["id"] == donation_id),
            None
        )
        
        assert preserved_donation is not None, "Donation should be preserved after family member deletion"
        assert preserved_donation["family_member_id"] == family_member_id
        
        print(f"✓ Donation history preserved after family member deletion")
        
        # ====================================================================
        # Test Complete
        # ====================================================================
        print("\n=== ✓ Complete E2E Flow Test Passed ===")


# ============================================================================
# E2E Test: Multiple Family Members and Beneficiary Selection
# Requirements: 9.1, 9.2, 9.3, 9.4, 16.4
# ============================================================================

class TestMultipleFamilyMembersBeneficiarySelection:
    """
    Test beneficiary selection with multiple family members:
    1. Create multiple family members
    2. Make donations for different beneficiaries
    3. Verify donation history grouping by beneficiary
    4. Test "Self" vs family member donations
    """
    
    def test_multiple_family_members_and_beneficiary_selection(
        self,
        client,
        db_session,
        test_donor,
        auth_headers,
        test_ngo,
        test_remedy
    ):
        """
        Test beneficiary selection with multiple family members
        
        Requirements: 9.1, 9.2, 9.3, 9.4, 16.4
        """
        
        print("\n=== Test: Multiple Family Members & Beneficiary Selection ===")
        
        # ====================================================================
        # Step 1: Create Multiple Family Members
        # ====================================================================
        print("\n--- Step 1: Create Multiple Family Members ---")
        
        family_members = []
        relationships = [
            ("Child", "Alice Doe", "2012-03-10"),
            ("Spouse", "Jane Doe", "1985-07-20"),
            ("Parent", "Robert Doe", "1960-01-15")
        ]
        
        for rel_type, name, birth_date in relationships:
            payload = {
                "name": name,
                "relationship_type": rel_type,
                "birth_date": birth_date,
                "birth_time": "10:00:00",
                "birth_place": "Test City"
            }
            
            response = client.post(
                "/api/family-members",
                json=payload,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            family_members.append(response.json())
            print(f"  ✓ Created: {name} ({rel_type})")
        
        assert len(family_members) == 3
        
        # ====================================================================
        # Step 2: Make Donations for Different Beneficiaries
        # ====================================================================
        print("\n--- Step 2: Make Donations for Different Beneficiaries ---")
        
        donations = []
        
        # Donation for Child
        donation_1 = client.post(
            "/api/donations",
            json={
                "ngo_id": test_ngo.id,
                "remedy_id": test_remedy.id,
                "amount": 500,
                "payment_method": "UPI",
                "family_member_id": family_members[0]["id"]  # Child
            },
            headers=auth_headers
        )
        assert donation_1.status_code == 201
        donations.append(donation_1.json())
        print(f"  ✓ Donation for Child: {family_members[0]['name']}")
        
        # Donation for Spouse
        donation_2 = client.post(
            "/api/donations",
            json={
                "ngo_id": test_ngo.id,
                "remedy_id": test_remedy.id,
                "amount": 750,
                "payment_method": "UPI",
                "family_member_id": family_members[1]["id"]  # Spouse
            },
            headers=auth_headers
        )
        assert donation_2.status_code == 201
        donations.append(donation_2.json())
        print(f"  ✓ Donation for Spouse: {family_members[1]['name']}")
        
        # Donation for Self (no family_member_id)
        donation_3 = client.post(
            "/api/donations",
            json={
                "ngo_id": test_ngo.id,
                "remedy_id": test_remedy.id,
                "amount": 1000,
                "payment_method": "UPI"
                # No family_member_id = donation for self
            },
            headers=auth_headers
        )
        assert donation_3.status_code == 201
        donations.append(donation_3.json())
        print(f"  ✓ Donation for Self (donor)")
        
        # ====================================================================
        # Step 3: Verify Donation History Grouping
        # ====================================================================
        print("\n--- Step 3: Verify Donation History ---")
        
        history_response = client.get(
            "/api/donations/history",
            headers=auth_headers
        )
        
        assert history_response.status_code == 200
        history_data = history_response.json()
        
        # Should have all 3 donations
        assert len(history_data["donations"]) >= 3
        
        # Verify each donation has correct beneficiary
        child_donations = [d for d in history_data["donations"] if d.get("family_member_id") == family_members[0]["id"]]
        spouse_donations = [d for d in history_data["donations"] if d.get("family_member_id") == family_members[1]["id"]]
        self_donations = [d for d in history_data["donations"] if d.get("family_member_id") is None]
        
        assert len(child_donations) >= 1
        assert len(spouse_donations) >= 1
        assert len(self_donations) >= 1
        
        print(f"  ✓ Donations grouped by beneficiary:")
        print(f"    - Child: {len(child_donations)} donation(s)")
        print(f"    - Spouse: {len(spouse_donations)} donation(s)")
        print(f"    - Self: {len(self_donations)} donation(s)")
        
        # ====================================================================
        # Step 4: Filter by Specific Family Member
        # ====================================================================
        print("\n--- Step 4: Filter by Specific Family Member ---")
        
        filtered_response = client.get(
            f"/api/donations/history?family_member_id={family_members[0]['id']}",
            headers=auth_headers
        )
        
        assert filtered_response.status_code == 200
        filtered_data = filtered_response.json()
        
        # All donations should be for the child
        for donation in filtered_data["donations"]:
            assert donation["family_member_id"] == family_members[0]["id"]
        
        print(f"  ✓ Filtered donations for {family_members[0]['name']}: {len(filtered_data['donations'])} donation(s)")
        
        print("\n=== ✓ Multiple Family Members Test Passed ===")


# ============================================================================
# E2E Test: Form Validation and Error Handling
# Requirements: 11.1, 11.2, 11.3, 11.4, 11.5, 11.6, 17.1, 17.3
# ============================================================================

class TestFamilyMemberFormValidation:
    """
    Test form validation and error handling:
    1. Invalid birth date (future date)
    2. Invalid birth date (before 1900)
    3. Missing required fields
    4. Invalid relationship type
    5. Proper error messages
    """
    
    def test_validation_birth_date_in_future(self, client, auth_headers):
        """Test validation prevents future birth dates (Requirement 11.2)"""
        
        future_date = date.today().replace(year=date.today().year + 1)
        payload = {
            "name": "Future Child",
            "relationship_type": "Child",
            "birth_date": future_date.isoformat(),
            "birth_time": "12:00:00",
            "birth_place": "Test City"
        }
        
        response = client.post(
            "/api/family-members",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 422
        assert "future" in response.text.lower()
        print("✓ Validation: Future birth date rejected")
    
    def test_validation_birth_date_before_1900(self, client, auth_headers):
        """Test validation prevents birth dates before 1900 (Requirement 11.2)"""
        
        payload = {
            "name": "Ancient Person",
            "relationship_type": "Parent",
            "birth_date": "1899-12-31",
            "birth_time": "12:00:00",
            "birth_place": "Test City"
        }
        
        response = client.post(
            "/api/family-members",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 422
        assert "1900" in response.text
        print("✓ Validation: Birth date before 1900 rejected")
    
    def test_validation_missing_required_fields(self, client, auth_headers):
        """Test validation for missing required fields (Requirement 11.1, 11.4)"""
        
        # Missing name
        payload = {
            "relationship_type": "Child",
            "birth_date": "2010-01-01",
            "birth_time": "12:00:00",
            "birth_place": "Test City"
        }
        
        response = client.post(
            "/api/family-members",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 422
        print("✓ Validation: Missing name rejected")
    
    def test_validation_invalid_relationship_type(self, client, auth_headers):
        """Test validation for invalid relationship type (Requirement 11.5)"""
        
        payload = {
            "name": "Test Person",
            "relationship_type": "InvalidRelationship",
            "birth_date": "2010-01-01",
            "birth_time": "12:00:00",
            "birth_place": "Test City"
        }
        
        response = client.post(
            "/api/family-members",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 422
        print("✓ Validation: Invalid relationship type rejected")


# ============================================================================
# E2E Test: Authorization and Security
# Requirements: 10.3, 10.6, 17.1
# ============================================================================

class TestFamilyMemberSecurity:
    """
    Test security and authorization:
    1. Unauthenticated access denied
    2. Cross-donor access denied
    3. JWT token validation
    """
    
    def test_unauthenticated_access_denied(self, client):
        """Test that unauthenticated requests are denied (Requirement 10.6)"""
        
        # Try to list family members without auth
        response = client.get("/api/family-members")
        assert response.status_code == 401
        print("✓ Security: Unauthenticated access denied")
    
    def test_cross_donor_access_denied(self, client, db_session):
        """Test that donors cannot access other donors' family members (Requirement 10.3)"""
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        # Create two donors
        donor1 = Donor(
            id=str(uuid.uuid4()),
            name="Donor 1",
            address="123 Test Street",
            password_hash=pwd_context.hash("Password123!"),
            is_active=True,
            is_verified=True
        )
        donor1.email = f"donor1_{uuid.uuid4().hex[:8]}@example.com"
        donor1.phone_number = "+1111111111"
        donor1.pan = "TEST11234F"
        donor1.aadhaar = "111111111111"
        
        donor2 = Donor(
            id=str(uuid.uuid4()),
            name="Donor 2",
            address="456 Test Street",
            password_hash=pwd_context.hash("Password123!"),
            is_active=True,
            is_verified=True
        )
        donor2.email = f"donor2_{uuid.uuid4().hex[:8]}@example.com"
        donor2.phone_number = "+2222222222"
        donor2.pan = "TEST21234F"
        donor2.aadhaar = "222222222222"
        
        db_session.add_all([donor1, donor2])
        db_session.commit()
        
        # Create auth headers for both donors
        from src.middleware.auth import create_access_token
        
        token1 = create_access_token(user_id=donor1.id, role="donor")
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        token2 = create_access_token(user_id=donor2.id, role="donor")
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # Donor 1 creates a family member
        payload = {
            "name": "Donor 1 Child",
            "relationship_type": "Child",
            "birth_date": "2010-01-01",
            "birth_time": "12:00:00",
            "birth_place": "Test City"
        }
        
        create_response = client.post(
            "/api/family-members",
            json=payload,
            headers=headers1
        )
        
        assert create_response.status_code == 201
        family_member_id = create_response.json()["id"]
        
        # Donor 2 tries to access Donor 1's family member
        access_response = client.get(
            f"/api/family-members/{family_member_id}",
            headers=headers2
        )
        
        assert access_response.status_code == 403
        print("✓ Security: Cross-donor access denied")


# ============================================================================
# E2E Test: Backward Compatibility
# Requirements: 18.1, 18.2, 18.3, 18.4
# ============================================================================

class TestBackwardCompatibility:
    """
    Test backward compatibility:
    1. Donations without family_member_id still work
    2. Existing donor flows unchanged
    3. Default to "Self" beneficiary
    """
    
    def test_donation_without_family_member_id(
        self,
        client,
        auth_headers,
        test_ngo,
        test_remedy
    ):
        """Test that donations without family_member_id still work (Requirement 18.1, 18.4)"""
        
        # Create donation without family_member_id (donor self-donation)
        payload = {
            "ngo_id": test_ngo.id,
            "remedy_id": test_remedy.id,
            "amount": 1000,
            "payment_method": "UPI"
            # No family_member_id
        }
        
        response = client.post(
            "/api/donations",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        donation_data = response.json()
        
        # family_member_id should be None or not present
        assert donation_data.get("family_member_id") is None
        
        print("✓ Backward Compatibility: Donation without family_member_id works")
    
    def test_donation_history_includes_self_donations(
        self,
        client,
        auth_headers,
        test_ngo,
        test_remedy
    ):
        """Test that donation history includes self-donations (Requirement 18.1, 18.2)"""
        
        # Create self-donation
        payload = {
            "ngo_id": test_ngo.id,
            "remedy_id": test_remedy.id,
            "amount": 500,
            "payment_method": "UPI"
        }
        
        donation_response = client.post(
            "/api/donations",
            json=payload,
            headers=auth_headers
        )
        
        assert donation_response.status_code == 201
        donation_id = donation_response.json()["id"]
        
        # Get donation history
        history_response = client.get(
            "/api/donations/history",
            headers=auth_headers
        )
        
        assert history_response.status_code == 200
        history_data = history_response.json()
        
        # Find self-donation
        self_donation = next(
            (d for d in history_data["donations"] if d["id"] == donation_id),
            None
        )
        
        assert self_donation is not None
        assert self_donation.get("family_member_id") is None
        
        print("✓ Backward Compatibility: Self-donations appear in history")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
