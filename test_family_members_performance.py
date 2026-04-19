"""Performance testing for family members endpoints"""
import requests
import time
import json

BASE_URL = "http://localhost:8000"

# Test credentials (will need to be created first)
TEST_PHONE = "+919876543210"
TEST_PASSWORD = "Test@1234"

def get_auth_token():
    """Get authentication token"""
    response = requests.post(
        f"{BASE_URL}/auth/donor/register",
        json={
            "name": "Performance Test User",
            "phone_number": TEST_PHONE,
            "password": TEST_PASSWORD,
            "email": f"perftest{int(time.time())}@example.com"
        }
    )
    
    if response.status_code == 201:
        return response.json()["access_token"]
    
    # Try login if registration fails
    response = requests.post(
        f"{BASE_URL}/auth/donor/login",
        json={
            "phone_number": TEST_PHONE,
            "password": TEST_PASSWORD
        }
    )
    
    if response.status_code == 200:
        return response.json()["access_token"]
    
    return None

def test_create_family_member(token):
    """Test family member creation performance (< 1000ms)"""
    headers = {"Authorization": f"Bearer {token}"}
    
    data = {
        "name": f"Test Member {int(time.time())}",
        "relationship_type": "Child",
        "birth_date": "2010-05-15",
        "birth_time": "10:30:00",
        "birth_place": "Mumbai, India"
    }
    
    start_time = time.time()
    response = requests.post(
        f"{BASE_URL}/api/family-members",
        json=data,
        headers=headers
    )
    end_time = time.time()
    
    duration_ms = (end_time - start_time) * 1000
    
    if response.status_code == 201:
        family_member_id = response.json()["id"]
        status = "✓ PASS" if duration_ms < 1000 else "✗ FAIL"
        print(f"{status} Create family member: {duration_ms:.2f}ms (target: < 1000ms)")
        return family_member_id
    else:
        print(f"✗ FAIL Create family member: {response.status_code} - {response.text[:100]}")
        return None

def test_list_family_members(token):
    """Test family member list performance (< 500ms)"""
    headers = {"Authorization": f"Bearer {token}"}
    
    start_time = time.time()
    response = requests.get(
        f"{BASE_URL}/api/family-members",
        headers=headers
    )
    end_time = time.time()
    
    duration_ms = (end_time - start_time) * 1000
    
    if response.status_code == 200:
        count = response.json()["total_count"]
        status = "✓ PASS" if duration_ms < 500 else "✗ FAIL"
        print(f"{status} List family members ({count} items): {duration_ms:.2f}ms (target: < 500ms)")
        return True
    else:
        print(f"✗ FAIL List family members: {response.status_code}")
        return False

def test_get_family_member_detail(token, family_member_id):
    """Test family member detail performance (< 300ms)"""
    headers = {"Authorization": f"Bearer {token}"}
    
    start_time = time.time()
    response = requests.get(
        f"{BASE_URL}/api/family-members/{family_member_id}",
        headers=headers
    )
    end_time = time.time()
    
    duration_ms = (end_time - start_time) * 1000
    
    if response.status_code == 200:
        status = "✓ PASS" if duration_ms < 300 else "✗ FAIL"
        print(f"{status} Get family member detail: {duration_ms:.2f}ms (target: < 300ms)")
        return True
    else:
        print(f"✗ FAIL Get family member detail: {response.status_code}")
        return False

def test_update_family_member(token, family_member_id):
    """Test family member update performance (< 800ms)"""
    headers = {"Authorization": f"Bearer {token}"}
    
    data = {
        "name": f"Updated Member {int(time.time())}"
    }
    
    start_time = time.time()
    response = requests.put(
        f"{BASE_URL}/api/family-members/{family_member_id}",
        json=data,
        headers=headers
    )
    end_time = time.time()
    
    duration_ms = (end_time - start_time) * 1000
    
    if response.status_code == 200:
        status = "✓ PASS" if duration_ms < 800 else "✗ FAIL"
        print(f"{status} Update family member: {duration_ms:.2f}ms (target: < 800ms)")
        return True
    else:
        print(f"✗ FAIL Update family member: {response.status_code}")
        return False

def main():
    print("=" * 70)
    print("FAMILY MEMBERS PERFORMANCE TESTING")
    print("=" * 70)
    
    # Get auth token
    print("\nAuthenticating...")
    token = get_auth_token()
    if not token:
        print("✗ Failed to authenticate")
        return False
    print("✓ Authenticated successfully")
    
    print("\n" + "-" * 70)
    print("PERFORMANCE TESTS")
    print("-" * 70)
    
    # Test 1: Create family member (< 1000ms)
    family_member_id = test_create_family_member(token)
    if not family_member_id:
        print("\n✗ Cannot proceed without family member ID")
        return False
    
    # Test 2: List family members (< 500ms)
    test_list_family_members(token)
    
    # Test 3: Get family member detail (< 300ms)
    test_get_family_member_detail(token, family_member_id)
    
    # Test 4: Update family member (< 800ms)
    test_update_family_member(token, family_member_id)
    
    print("\n" + "=" * 70)
    print("PERFORMANCE TESTING COMPLETE")
    print("=" * 70)
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
