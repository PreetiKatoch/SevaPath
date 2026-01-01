"""
Test script to verify receipt download by donation ID endpoint
"""
import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"
TEST_PHONE = "+919999999999"
TEST_PASSWORD = "TestDonor123!"

def test_receipt_download():
    """Test the new receipt download by donation ID endpoint"""
    
    print("=" * 60)
    print("Testing Receipt Download by Donation ID")
    print("=" * 60)
    
    # Step 1: Login
    print("\n1. Logging in...")
    login_response = requests.post(
        f"{BASE_URL}/auth/donor/login",
        json={
            "phone_number": TEST_PHONE,
            "password": TEST_PASSWORD
        }
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        print(login_response.text)
        return
    
    login_data = login_response.json()
    token = login_data["access_token"]
    print(f"✅ Login successful")
    
    # Step 2: Get donation history
    print("\n2. Fetching donation history...")
    headers = {"Authorization": f"Bearer {token}"}
    
    history_response = requests.get(
        f"{BASE_URL}/api/donations/history",
        headers=headers,
        params={"limit": 10}
    )
    
    if history_response.status_code != 200:
        print(f"❌ Failed to fetch history: {history_response.status_code}")
        print(history_response.text)
        return
    
    history_data = history_response.json()
    donations = history_data.get("donations", [])
    
    if not donations:
        print("❌ No donations found in history")
        return
    
    print(f"✅ Found {len(donations)} donation(s)")
    
    # Step 3: Try to download receipt for first completed donation
    print("\n3. Testing receipt download...")
    
    completed_donation = None
    for donation in donations:
        if donation.get("status") == "completed":
            completed_donation = donation
            break
    
    if not completed_donation:
        print("❌ No completed donations found")
        return
    
    donation_id = completed_donation["id"]
    receipt_id = completed_donation.get("receipt_id")
    
    print(f"   Donation ID: {donation_id}")
    print(f"   Receipt ID: {receipt_id or 'None (will be generated)'}")
    print(f"   Amount: ₹{completed_donation['amount']}")
    print(f"   NGO: {completed_donation.get('ngo', {}).get('name', 'Unknown')}")
    
    # Test the new endpoint
    print("\n4. Downloading receipt by donation ID...")
    download_response = requests.get(
        f"{BASE_URL}/api/receipts/donation/{donation_id}/download",
        headers=headers
    )
    
    if download_response.status_code == 200:
        print(f"✅ Receipt downloaded successfully!")
        print(f"   Content-Type: {download_response.headers.get('content-type')}")
        print(f"   Content-Length: {len(download_response.content)} bytes")
        
        # Save to file for verification
        filename = f"test_receipt_{donation_id}.pdf"
        with open(filename, "wb") as f:
            f.write(download_response.content)
        print(f"   Saved to: {filename}")
        
    else:
        print(f"❌ Download failed: {download_response.status_code}")
        print(f"   Error: {download_response.text}")
    
    print("\n" + "=" * 60)
    print("Test Complete")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_receipt_download()
    except Exception as e:
        print(f"\n❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
