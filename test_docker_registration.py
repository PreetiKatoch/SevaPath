"""Test donor registration in Docker environment"""
import requests
import json

# Test data
registration_data = {
    "name": "Test Donor Docker",
    "phone_number": "+919999999999",
    "email": "testdocker@example.com",
    "password": "TestPassword123!",
    "pan": "ABCDE1234F",
    "aadhaar": "123456789012",
    "address": "Test Address, Mumbai",
    "preferred_language": "en",
    "share_contact_with_ngos": True,
    "share_contact_with_third_parties": False,
    "allow_marketing_communications": True
}

# Register donor
print("Testing donor registration in Docker...")
print(f"URL: http://localhost:8000/donors/register")
print(f"Data: {json.dumps(registration_data, indent=2)}")

try:
    response = requests.post(
        "http://localhost:8000/donors/register",
        json=registration_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 201:
        print("\n✓ Registration successful!")
    else:
        print(f"\n✗ Registration failed: {response.json().get('detail', 'Unknown error')}")
        
except Exception as e:
    print(f"\n✗ Error: {str(e)}")
