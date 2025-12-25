"""Test donor registration after fix"""
import requests
import json

# Test data
donor_data = {
    "pan": "ABCDE1234F",
    "aadhaar": "123456789012",
    "name": "Test Donor",
    "email": "test@example.com",
    "phone_number": "+919876543210",
    "password": "SecurePass123!",
    "address": "123 Test Street, Mumbai",
    "privacy_settings": {
        "share_contact_with_ngos": False,
        "share_contact_with_third_parties": False,
        "allow_marketing_communications": False
    },
    "preferred_language": "en"
}

# Test registration
print("Testing donor registration...")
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
