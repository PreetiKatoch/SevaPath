"""Test script to verify recurring donation creation"""
import requests
import json
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8000"

def test_recurring_donation_creation():
    """Test that recurring donations are created correctly"""
    
    print("=" * 60)
    print("Testing Recurring Donation Creation")
    print("=" * 60)
    
    # You'll need to replace this with a valid donor token
    token = input("Enter donor JWT token (or press Enter to skip): ").strip()
    
    if not token:
        print("\nSkipping test - no token provided")
        print("\nTo get a token:")
        print("1. Login via the donor app or API")
        print("2. Copy the JWT token from the response")
        return
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Get donor ID from token (you might need to decode JWT or get from profile)
    print("\n1. Getting donor profile...")
    profile_response = requests.get(
        f"{BASE_URL}/donors/me",
        headers=headers
    )
    
    if profile_response.status_code != 200:
        print(f"❌ Failed to get profile: {profile_response.status_code}")
        return
    
    donor_data = profile_response.json()
    donor_id = donor_data.get("id")
    print(f"✅ Donor ID: {donor_id}")
    
    # Get an NGO to donate to
    ngo_id = input("\nEnter NGO ID (or press Enter to search): ").strip()
    
    if not ngo_id:
        print("\n2. Searching for NGOs...")
        ngo_response = requests.get(
            f"{BASE_URL}/search/ngos",
            params={"limit": 5}
        )
        
        if ngo_response.status_code == 200:
            ngos = ngo_response.json().get("ngos", [])
            if ngos:
                ngo_id = ngos[0]["id"]
                print(f"✅ Using NGO: {ngos[0]['name']} (ID: {ngo_id})")
            else:
                print("❌ No NGOs found")
                return
        else:
            print(f"❌ Failed to search NGOs: {ngo_response.status_code}")
            return
    
    # Test 1: Create One-Time Donation
    print("\n" + "=" * 60)
    print("TEST 1: Creating One-Time Donation")
    print("=" * 60)
    
    one_time_data = {
        "donor_id": donor_id,
        "ngo_id": ngo_id,
        "amount": 100,
        "currency": "INR",
        "payment_method": "upi_vpa",
        "is_anonymous": False
    }
    
    print(f"\nPayload: {json.dumps(one_time_data, indent=2)}")
    
    one_time_response = requests.post(
        f"{BASE_URL}/api/donations/one-time",
        headers=headers,
        json=one_time_data
    )
    
    if one_time_response.status_code in [200, 201]:
        result = one_time_response.json()
        donation_id = result.get("donation_id")
        print(f"✅ One-time donation created: {donation_id}")
        
        # Verify it's not recurring
        donation_detail = requests.get(
            f"{BASE_URL}/api/donations/{donation_id}",
            headers=headers
        )
        
        if donation_detail.status_code == 200:
            donation = donation_detail.json()
            is_recurring = donation.get("is_recurring", False)
            print(f"   is_recurring: {is_recurring}")
            
            if not is_recurring:
                print("   ✅ Correctly marked as non-recurring")
            else:
                print("   ❌ ERROR: Should not be recurring!")
    else:
        print(f"❌ Failed to create one-time donation: {one_time_response.status_code}")
        print(f"   Response: {one_time_response.text}")
    
    # Test 2: Create Recurring Donation
    print("\n" + "=" * 60)
    print("TEST 2: Creating Recurring Donation")
    print("=" * 60)
    
    recurring_data = {
        "donor_id": donor_id,
        "ngo_id": ngo_id,
        "amount": 200,
        "currency": "INR",
        "frequency": "monthly",
        "payment_method": "upi_vpa",
        "scheduling_type": "simple",
        "calendar_system": "gregorian"
    }
    
    print(f"\nPayload: {json.dumps(recurring_data, indent=2)}")
    
    recurring_response = requests.post(
        f"{BASE_URL}/api/donations/recurring",
        headers=headers,
        json=recurring_data
    )
    
    if recurring_response.status_code in [200, 201]:
        result = recurring_response.json()
        recurring_id = result.get("id")
        print(f"✅ Recurring donation created: {recurring_id}")
        print(f"   Frequency: {result.get('frequency')}")
        print(f"   Next Payment: {result.get('next_payment_date')}")
        print(f"   Status: {result.get('status')}")
        
        # Check if any donations were created
        print("\n3. Checking donation history...")
        history_response = requests.get(
            f"{BASE_URL}/api/donations/history",
            headers=headers,
            params={"limit": 10}
        )
        
        if history_response.status_code == 200:
            history = history_response.json()
            donations = history.get("donations", [])
            
            recurring_donations = [d for d in donations if d.get("is_recurring")]
            print(f"   Total donations: {len(donations)}")
            print(f"   Recurring donations: {len(recurring_donations)}")
            
            if recurring_donations:
                print("\n   Recurring Donations Found:")
                for d in recurring_donations[:3]:  # Show first 3
                    print(f"   - ID: {d['id']}")
                    print(f"     Amount: ₹{d['amount']}")
                    print(f"     Recurring ID: {d.get('recurring_donation_id')}")
                    print(f"     Next Payment: {d.get('next_payment_date')}")
                    print()
    else:
        print(f"❌ Failed to create recurring donation: {recurring_response.status_code}")
        print(f"   Response: {recurring_response.text}")
    
    print("\n" + "=" * 60)
    print("Test Complete!")
    print("=" * 60)
    print("\nSummary:")
    print("- One-time donations should have is_recurring = false")
    print("- Recurring donations should have is_recurring = true")
    print("- Recurring donations should have a recurring_donation_id")
    print("- Recurring donations should show next_payment_date")

if __name__ == "__main__":
    test_recurring_donation_creation()
