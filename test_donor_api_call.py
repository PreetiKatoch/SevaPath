"""
Quick test to verify donor API calls work with authentication
"""

import sys
import requests

# Test configuration
BASE_URL = "http://localhost:8000"
PHONE = "+919876543210"  # Test donor from test_donation_payment_flow.py
PASSWORD = "TestPassword123!"

def test_donor_flow():
    """Test the complete donor authentication and API call flow"""
    
    print("=" * 60)
    print("Testing Donor API Flow")
    print("=" * 60)
    
    # Step 1: Login
    print("\n1. Logging in...")
    login_response = requests.post(
        f"{BASE_URL}/auth/donor/login",
        json={
            "phone_number": PHONE,
            "password": PASSWORD
        }
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        print(f"   Response: {login_response.text}")
        return False
    
    login_data = login_response.json()
    token = login_data.get("access_token")
    print(f"✅ Login successful")
    print(f"   Token: {token[:20]}...")
    
    # Step 2: Get current user
    print("\n2. Getting current user...")
    headers = {"Authorization": f"Bearer {token}"}
    user_response = requests.get(
        f"{BASE_URL}/donors/me",
        headers=headers
    )
    
    if user_response.status_code != 200:
        print(f"❌ Get user failed: {user_response.status_code}")
        print(f"   Response: {user_response.text}")
        return False
    
    user_data = user_response.json()
    print(f"✅ Got user data")
    print(f"   User ID: {user_data.get('id')}")
    print(f"   Name: {user_data.get('name')}")
    
    # Step 3: Try to create a donation
    print("\n3. Creating donation...")
    donation_data = {
        "donor_id": user_data.get('id'),
        "ngo_id": "b572e179-9352-4130-a824-a8086b9a041d",  # UDAAN NGO
        "amount": 500.0,
        "currency": "INR",
        "payment_method": "upi_vpa",
        "is_anonymous": False
    }
    
    donation_response = requests.post(
        f"{BASE_URL}/api/donations/one-time",
        json=donation_data,
        headers=headers
    )
    
    if donation_response.status_code not in [200, 201]:
        print(f"❌ Create donation failed: {donation_response.status_code}")
        print(f"   Response: {donation_response.text}")
        return False
    
    donation_result = donation_response.json()
    print(f"✅ Donation created")
    print(f"   Donation ID: {donation_result.get('donation_id')}")
    print(f"   Session ID: {donation_result.get('session_id')}")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    try:
        success = test_donor_flow()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
