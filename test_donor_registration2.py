"""Test donor registration with different data"""
import requests
import json

# Test data - different donor
donor_data = {
    "pan": "XYZAB5678C",
    "aadhaar": "987654321098",
    "name": "Another Test Donor",
    "email": "another@example.com",
    "phone_number": "+919876543211",
    "password": "SecurePass456!",
    "address": "456 Another Street, Delhi",
    "privacy_settings": {
        "share_contact_with_ngos": True,
        "share_contact_with_third_parties": False,
        "allow_marketing_communications": True
    },
    "preferred_language": "hi"  # Hindi
}

# Test registration
print("Testing donor registration with Hindi language preference...")
print(f"URL: http://localhost:8000/donors/register")
print(f"Data: {json.dumps(donor_data, indent=2)}")
print()

try:
    response = requests.post(
        "http://localhost:8000/donors/register",
        json=donor_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 201:
        print("\n✅ SUCCESS: Donor registered successfully!")
    else:
        print(f"\n❌ FAILED: {response.json().get('detail', 'Unknown error')}")
        
except requests.exceptions.ConnectionError:
    print("❌ ERROR: Could not connect to server")
    print("Make sure the server is running: python -m uvicorn src.main:app --reload")
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
