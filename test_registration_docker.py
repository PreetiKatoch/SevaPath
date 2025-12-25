"""Test donor registration in Docker environment"""
import requests
import json

# Test registration endpoint (without /api prefix)
url = "http://localhost:8000/donors/register"

# Test data with correct field names
test_donor = {
    "name": "Docker Test User",
    "email": "test_docker_user@example.com",
    "password": "TestPassword123!",
    "phone_number": "9876543210",
    "address": "123 Test Street, Test City",
    "pan": "ABCDE1234F",
    "aadhaar": "123456789012",
    "preferred_language": "en",
    "privacy_settings": {
        "share_contact_with_ngos": False,
        "share_contact_with_third_parties": False,
        "allow_marketing_communications": False
    }
}

print("Testing donor registration...")
print(f"URL: {url}")
print(f"Data: {json.dumps(test_donor, indent=2)}")
print("\nSending request...")

try:
    response = requests.post(url, json=test_donor)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 201:
        print("\n✅ Registration successful!")
    elif response.status_code == 400:
        print("\n⚠️ Registration failed - validation error or user already exists")
    else:
        print(f"\n❌ Registration failed with status {response.status_code}")
        
except Exception as e:
    print(f"\n❌ Error: {e}")
