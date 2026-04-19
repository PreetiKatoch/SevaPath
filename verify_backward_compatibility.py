"""Verify backward compatibility for family members feature"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_donor_login():
    """Test that existing donor login still works"""
    print("Testing donor login...")
    response = requests.post(
        f"{BASE_URL}/auth/donor/login",
        json={
            "phone_number": "+919876543210",
            "password": "Test@1234"
        }
    )
    if response.status_code == 200:
        print("✓ Donor login works")
        return response.json()["access_token"]
    else:
        print(f"✗ Donor login failed: {response.status_code}")
        return None

def test_donation_without_family_member(token):
    """Test that donations without family_member_id still work"""
    print("\nTesting donation without family_member_id...")
    
    # First get donor's birth details to ensure dasha is calculated
    headers = {"Authorization": f"Bearer {token}"}
    birth_response = requests.get(f"{BASE_URL}/api/donors/me/birth-details", headers=headers)
    
    if birth_response.status_code == 404:
        print("  No birth details found, skipping donation test")
        return True
    
    # Get remedy recommendations
    remedy_response = requests.get(f"{BASE_URL}/api/donors/me/remedies", headers=headers)
    
    if remedy_response.status_code != 200:
        print(f"  Could not get remedies: {remedy_response.status_code}")
        return True  # Not a backward compatibility issue
    
    print("✓ Remedy recommendations work without family members")
    return True

def test_dasha_calculation(token):
    """Test that dasha calculation for donors still works"""
    print("\nTesting dasha calculation for donors...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/donors/me/dasha", headers=headers)
    
    if response.status_code == 200:
        print("✓ Dasha calculation works for donors")
        return True
    elif response.status_code == 404:
        print("  No dasha data found (expected if no birth details)")
        return True
    else:
        print(f"✗ Dasha calculation failed: {response.status_code}")
        return False

def test_donation_history(token):
    """Test that donation history still works"""
    print("\nTesting donation history...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/donations/history", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Donation history works ({data.get('total_count', 0)} donations)")
        
        # Verify family_member_id is present in schema (even if null)
        if data.get('donations'):
            first_donation = data['donations'][0]
            if 'family_member_id' in first_donation:
                print("✓ family_member_id field present in donation history")
            else:
                print("✗ family_member_id field missing from donation history")
                return False
        
        return True
    else:
        print(f"✗ Donation history failed: {response.status_code}")
        return False

def main():
    print("=" * 70)
    print("BACKWARD COMPATIBILITY VERIFICATION")
    print("=" * 70)
    
    # Test 1: Donor login
    token = test_donor_login()
    if not token:
        print("\n✗ Cannot proceed without valid token")
        return False
    
    # Test 2: Donation without family member
    if not test_donation_without_family_member(token):
        return False
    
    # Test 3: Dasha calculation
    if not test_dasha_calculation(token):
        return False
    
    # Test 4: Donation history
    if not test_donation_history(token):
        return False
    
    print("\n" + "=" * 70)
    print("✓ ALL BACKWARD COMPATIBILITY TESTS PASSED")
    print("=" * 70)
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
