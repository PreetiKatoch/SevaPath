"""
Test script to verify donor dashboard and receipts API fixes
"""
import requests
import sys

BASE_URL = "http://localhost:8000"

def test_login():
    """Test donor login"""
    print("Testing donor login...")
    response = requests.post(
        f"{BASE_URL}/auth/donor/login",
        json={
            "phone_number": "+919876543210",  # Adjust to actual test donor phone
            "password": "TestDonor123!"
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Login successful")
        return data.get("access_token")
    else:
        print(f"✗ Login failed: {response.status_code}")
        print(f"  Response: {response.text}")
        return None


def test_get_donations(token):
    """Test GET /api/donations endpoint"""
    print("\nTesting GET /api/donations...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/donations", headers=headers)
    
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"✓ Donations endpoint working")
            print(f"  Response type: {type(data)}")
            
            if isinstance(data, dict):
                donations = data.get("donations", [])
                print(f"  Total donations: {data.get('total_count', len(donations))}")
                if donations:
                    print(f"  Sample donation fields: {list(donations[0].keys())}")
            else:
                print(f"  Donations count: {len(data)}")
            
            return True
        except Exception as e:
            print(f"✗ Failed to parse JSON: {e}")
            print(f"  Response: {response.text[:200]}")
            return False
    else:
        print(f"✗ Donations endpoint failed: {response.status_code}")
        print(f"  Response: {response.text}")
        return False


def test_get_receipts(token):
    """Test GET /receipts endpoint"""
    print("\nTesting GET /receipts...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/receipts", headers=headers)
    
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"✓ Receipts endpoint working")
            print(f"  Response type: {type(data)}")
            
            if isinstance(data, list):
                print(f"  Receipts count: {len(data)}")
                if data:
                    print(f"  Sample receipt fields: {list(data[0].keys())}")
                    # Check for donation_date field
                    if 'donation_date' in data[0]:
                        print(f"  ✓ donation_date field present")
                    else:
                        print(f"  ✗ donation_date field missing")
            elif isinstance(data, dict):
                receipts = data.get("receipts", [])
                print(f"  Receipts count: {len(receipts)}")
                if receipts:
                    print(f"  Sample receipt fields: {list(receipts[0].keys())}")
            
            return True
        except Exception as e:
            print(f"✗ Failed to parse JSON: {e}")
            print(f"  Response: {response.text[:200]}")
            return False
    else:
        print(f"✗ Receipts endpoint failed: {response.status_code}")
        print(f"  Response: {response.text}")
        return False


def main():
    print("=" * 80)
    print("Donor Dashboard and Receipts API Fix - Test Script")
    print("=" * 80)
    
    # Test login
    token = test_login()
    if not token:
        print("\n✗ Cannot proceed without authentication token")
        print("\nNote: Make sure you have a test donor with:")
        print("  - Phone: +919876543210 (or update script)")
        print("  - Password: TestDonor123!")
        print("  - Account verified and active")
        print("\nYou can create one using: python create_test_donor.py")
        print("Or verify existing: python force_verify_donor.py --email testdonor1@example.com")
        sys.exit(1)
    
    # Test donations endpoint
    donations_ok = test_get_donations(token)
    
    # Test receipts endpoint
    receipts_ok = test_get_receipts(token)
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Login: ✓")
    print(f"Donations API: {'✓' if donations_ok else '✗'}")
    print(f"Receipts API: {'✓' if receipts_ok else '✗'}")
    
    if donations_ok and receipts_ok:
        print("\n✓ All tests passed!")
        print("\nYou can now:")
        print("  1. Login at http://localhost:8000/login")
        print("  2. View dashboard at http://localhost:8000/dashboard")
        print("  3. View receipts at http://localhost:8000/receipts")
        sys.exit(0)
    else:
        print("\n✗ Some tests failed")
        print("\nTroubleshooting:")
        print("  1. Make sure the server is running: python -m uvicorn src.main:app --reload")
        print("  2. Check server logs for errors")
        print("  3. Verify test donor has donations and receipts")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
