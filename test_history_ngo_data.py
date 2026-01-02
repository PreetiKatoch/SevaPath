"""Test donation history NGO data"""
import requests
import json

BASE_URL = "http://localhost:8000"

# Step 1: Login
print("Step 1: Logging in...")
login_response = requests.post(
    f"{BASE_URL}/auth/donor/login",
    json={
        "phone_number": "9876543210",
        "password": "Test@1234"
    }
)

if login_response.status_code != 200:
    print(f"❌ Login failed: {login_response.status_code}")
    print(login_response.text)
    exit(1)

login_data = login_response.json()
token = login_data.get("access_token")

if not token:
    print("❌ No access token in response")
    print(json.dumps(login_data, indent=2))
    exit(1)

print(f"✅ Login successful")

# Step 2: Get donation history
print("\nStep 2: Fetching donation history...")
headers = {"Authorization": f"Bearer {token}"}

history_response = requests.get(
    f"{BASE_URL}/api/donations/history?limit=5",
    headers=headers
)

if history_response.status_code != 200:
    print(f"❌ History request failed: {history_response.status_code}")
    print(history_response.text)
    exit(1)

history_data = history_response.json()
print(f"✅ History retrieved")

# Step 3: Analyze the response
print("\n=== DONATION HISTORY RESPONSE ===")
print(json.dumps(history_data, indent=2))

donations = history_data.get("donations", [])
print(f"\n=== FOUND {len(donations)} DONATIONS ===")

for i, donation in enumerate(donations, 1):
    print(f"\nDonation {i}:")
    print(f"  ID: {donation.get('id')}")
    print(f"  Amount: {donation.get('amount')}")
    print(f"  NGO ID: {donation.get('ngo_id')}")
    print(f"  NGO Object: {donation.get('ngo')}")
    if donation.get('ngo'):
        print(f"  NGO Name: {donation['ngo'].get('name')}")
        print(f"  NGO Causes: {donation['ngo'].get('causes')}")
    else:
        print("  ⚠️ NGO object is missing!")
