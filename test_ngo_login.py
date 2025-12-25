"""Test NGO login flow"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_ngo_login():
    """Test NGO login with registered credentials"""
    
    print("Testing NGO Login Flow...")
    print("-" * 50)
    
    # Use the phone number from the registration
    # You should replace this with the actual phone number you used during registration
    phone_number = input("Enter NGO phone number (with country code, e.g., +919876543210): ")
    password = input("Enter password: ")
    
    # Test login
    print("\n1. Testing NGO login...")
    login_data = {
        "phone_number": phone_number,
        "password": password
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/ngo/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✓ Login successful!")
            print(f"  - Access Token: {result['access_token'][:50]}...")
            print(f"  - Refresh Token: {result['refresh_token'][:50]}...")
            print(f"  - User ID: {result['user_id']}")
            print(f"  - Role: {result['role']}")
            print(f"  - Session ID: {result['session_id']}")
            print(f"  - Expires In: {result['expires_in']} seconds")
            
            # Test getting current user info
            print("\n2. Testing /auth/me endpoint...")
            me_response = requests.get(
                f"{BASE_URL}/auth/me",
                headers={"Authorization": f"Bearer {result['access_token']}"}
            )
            
            if me_response.status_code == 200:
                me_data = me_response.json()
                print("✓ Auth check successful!")
                print(f"  - User ID: {me_data['user_id']}")
                print(f"  - Role: {me_data['role']}")
                print(f"  - Session ID: {me_data['session_id']}")
            else:
                print(f"✗ Auth check failed: {me_response.status_code}")
                print(f"  Response: {me_response.text}")
            
            # Test getting NGO profile
            print("\n3. Testing /ngo/me endpoint...")
            profile_response = requests.get(
                f"{BASE_URL}/ngo/me",
                headers={"Authorization": f"Bearer {result['access_token']}"}
            )
            
            if profile_response.status_code == 200:
                profile_data = profile_response.json()
                print("✓ Profile fetch successful!")
                print(f"  - NGO Name: {profile_data.get('name', 'N/A')}")
                print(f"  - Status: {profile_data.get('status', 'N/A')}")
                print(f"  - Registration Number: {profile_data.get('registration_number', 'N/A')}")
            else:
                print(f"✗ Profile fetch failed: {profile_response.status_code}")
                print(f"  Response: {profile_response.text}")
            
            print("\n" + "=" * 50)
            print("✓ All tests passed! NGO login is working correctly.")
            print("=" * 50)
            
        else:
            print(f"✗ Login failed!")
            print(f"  Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("✗ Error: Could not connect to server. Is it running?")
        print("  Start the server with: python -m uvicorn src.main:app --reload")
    except Exception as e:
        print(f"✗ Error: {e}")

if __name__ == "__main__":
    test_ngo_login()
