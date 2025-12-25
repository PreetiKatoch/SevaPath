"""Test donor login"""
import requests
import json

# Login data - using the first donor we registered
login_data = {
    "phone_number": "+919876543210",
    "password": "SecurePass123!"
}

# Test login
print("Testing donor login...")
print(f"URL: http://localhost:8000/auth/donor/login")
print(f"Data: {json.dumps(login_data, indent=2)}")
print()

try:
    response = requests.post(
        "http://localhost:8000/auth/donor/login",
        json=login_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    
    # Try to parse as JSON
    try:
        response_json = response.json()
        print(f"Response: {json.dumps(response_json, indent=2)}")
        
        if response.status_code == 200:
            print("\n✅ SUCCESS: Donor logged in successfully!")
            print(f"Access Token: {response_json.get('access_token', 'N/A')[:50]}...")
        else:
            print(f"\n❌ FAILED: {response_json.get('detail', 'Unknown error')}")
    except json.JSONDecodeError:
        print(f"Response (not JSON): {response.text[:500]}")
        print("\n❌ FAILED: Server returned non-JSON response (likely an error)")
        
except requests.exceptions.ConnectionError:
    print("❌ ERROR: Could not connect to server")
    print("Make sure the server is running: python -m uvicorn src.main:app --reload")
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
