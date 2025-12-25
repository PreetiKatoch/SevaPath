#!/usr/bin/env python
"""
Test script for NGO registration
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_ngo_registration():
    """Test NGO registration endpoint"""
    
    ngo_data = {
        "name": "Test NGO for Education",
        "registration_number": "NGO/2024/TEST001",
        "pan": "ABCDE1234F",
        "description": "A test NGO focused on education for underprivileged children",
        "phone_number": "+919876543210",
        "email": "test@testngo.org",
        "website": "https://testngo.org",
        "address": "123 Test Street, Test Area",
        "city": "Mumbai",
        "state": "Maharashtra",
        "causes": ["education", "child_welfare"],
        "bank_account": {
            "account_holder_name": "Test NGO for Education",
            "account_number": "1234567890",
            "ifsc_code": "SBIN0001234",
            "bank_name": "State Bank of India",
            "branch_name": "Test Branch"
        },
        "compliance_certificates": [],
        "legal_disputes": [],
        "password": "testpass123"
    }
    
    print("Testing NGO Registration...")
    print(f"URL: {BASE_URL}/ngo/register")
    print(f"Data: {json.dumps(ngo_data, indent=2)}")
    print()
    
    try:
        response = requests.post(
            f"{BASE_URL}/ngo/register",
            json=ngo_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 201:
            print("\n✓ NGO Registration Successful!")
            print("\nYou can now login at: http://localhost:8000/ngo/login")
            print(f"Phone: {ngo_data['phone_number']}")
            print(f"Password: {ngo_data['password']}")
            return True
        else:
            print("\n✗ NGO Registration Failed!")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ Error: Could not connect to server")
        print("Make sure the server is running: python -m src.main")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_ngo_login(phone_number, password):
    """Test NGO login endpoint"""
    
    print("\n" + "="*50)
    print("Testing NGO Login...")
    print(f"URL: {BASE_URL}/auth/ngo/login")
    print(f"Phone: {phone_number}")
    print()
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/ngo/login",
            json={
                "phone_number": phone_number,
                "password": password
            },
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("\n✓ NGO Login Successful!")
            data = response.json()
            print(f"\nAccess Token: {data['access_token'][:50]}...")
            print(f"User ID: {data['user_id']}")
            print(f"Role: {data['role']}")
            return True
        else:
            print("\n✗ NGO Login Failed!")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


if __name__ == '__main__':
    print("="*50)
    print("NGO Registration & Login Test")
    print("="*50)
    print()
    
    # Test registration
    success = test_ngo_registration()
    
    if success:
        # Test login
        test_ngo_login("+919876543210", "testpass123")
    
    print("\n" + "="*50)
    print("Test Complete")
    print("="*50)
