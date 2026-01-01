"""Test that donation history includes NGO data"""
import requests
import json

BASE_URL = "http://localhost:8000"

# Login
print("=== Testing NGO Data in Donation History ===\n")
print("Step 1: Logging in...")

login_data = {
    "phone_number": "+919999999999",
    "password": "Test@1234"
}

response = requests.post(f"{BASE_URL}/auth/donor/login", json=login_data)
if response.status_code == 200:
    token = response.json()["access_token"]
    print(f"✓ Login successful\n")
else:
    print(f"✗ Login failed: {response.status_code}")
    print(response.text)
    exit(1)

# Get donation history
print("Step 2: Fetching donation history...")
headers = {"Authorization": f"Bearer {token}"}

response = requests.get(f"{BASE_URL}/api/donations/history?limit=5", headers=headers)
if response.status_code == 200:
    data = response.json()
    donations = data.get("donations", [])
    print(f"✓ Found {len(donations)} donations\n")
    
    if donations:
        print("=== Donation Details ===")
        for i, donation in enumerate(donations[:3], 1):
            print(f"\n{i}. Donation ID: {donation['id'][:8]}...")
            print(f"   Amount: ₹{donation['amount']}")
            print(f"   Status: {donation['status']}")
            
            # Check if NGO data is present
            if 'ngo' in donation and donation['ngo']:
                ngo = donation['ngo']
                print(f"   ✓ NGO Name: {ngo.get('name', 'N/A')}")
                print(f"   ✓ NGO City: {ngo.get('city', 'N/A')}")
                print(f"   ✓ NGO Causes: {', '.join(ngo.get('causes', []))}")
            else:
                print(f"   ✗ NGO data missing!")
                print(f"   NGO ID: {donation.get('ngo_id', 'N/A')}")
        
        # Print full JSON for first donation
        print("\n=== Full JSON for First Donation ===")
        print(json.dumps(donations[0], indent=2))
    else:
        print("No donations found")
else:
    print(f"✗ Failed to get history: {response.status_code}")
    print(response.text)
