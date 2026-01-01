"""Test receipt download by donation ID - Debug version"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

# Configuration
BASE_URL = "http://localhost:8000"

# Get a valid token (you'll need to login first)
print("=== Testing Receipt Download by Donation ID ===\n")

# Step 1: Login to get token
print("Step 1: Logging in...")
login_data = {
    "phone_number": "+919876543210",  # Update with your test donor phone
    "password": "Test@1234"
}

try:
    response = requests.post(f"{BASE_URL}/auth/donor/login", json=login_data)
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✓ Login successful, token: {token[:20]}...")
    else:
        print(f"✗ Login failed: {response.status_code} - {response.text}")
        exit(1)
except Exception as e:
    print(f"✗ Login error: {e}")
    exit(1)

# Step 2: Get donation history
print("\nStep 2: Getting donation history...")
headers = {"Authorization": f"Bearer {token}"}

try:
    response = requests.get(f"{BASE_URL}/api/donations/history?limit=5", headers=headers)
    if response.status_code == 200:
        data = response.json()
        donations = data.get("donations", [])
        print(f"✓ Found {len(donations)} donations")
        
        if donations:
            print("\nRecent donations:")
            for i, d in enumerate(donations[:5], 1):
                print(f"  {i}. ID: {d['id'][:8]}... | Status: {d['status']} | Amount: {d['amount']} | Receipt: {'Yes' if d.get('receipt_id') else 'No'}")
            
            # Find a completed donation
            completed = [d for d in donations if d['status'] == 'completed']
            if completed:
                test_donation = completed[0]
                print(f"\n✓ Using completed donation: {test_donation['id']}")
                
                # Step 3: Try to download receipt
                print("\nStep 3: Attempting to download receipt...")
                download_url = f"{BASE_URL}/api/receipts/donation/{test_donation['id']}/download"
                print(f"URL: {download_url}")
                
                response = requests.get(download_url, headers=headers)
                print(f"Response status: {response.status_code}")
                print(f"Response headers: {dict(response.headers)}")
                
                if response.status_code == 200:
                    print(f"✓ Receipt downloaded successfully! Size: {len(response.content)} bytes")
                    
                    # Save to file
                    filename = f"test_receipt_{test_donation['id'][:8]}.pdf"
                    with open(filename, 'wb') as f:
                        f.write(response.content)
                    print(f"✓ Saved to {filename}")
                else:
                    print(f"✗ Download failed: {response.status_code}")
                    print(f"Response: {response.text}")
            else:
                print("\n✗ No completed donations found")
                print("Donation statuses:", [d['status'] for d in donations])
        else:
            print("✗ No donations found")
    else:
        print(f"✗ Failed to get history: {response.status_code} - {response.text}")
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
