"""Test script to verify recurring donation display in history"""
import requests
import json
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8000"

def test_donation_history_with_recurring():
    """Test that donation history includes recurring information"""
    
    print("=" * 60)
    print("Testing Donation History with Recurring Information")
    print("=" * 60)
    
    # You'll need to replace this with a valid donor token
    # Get it by logging in first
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
    
    # Get donation history
    print("\n1. Fetching donation history...")
    response = requests.get(
        f"{BASE_URL}/api/donations/history",
        headers=headers,
        params={"limit": 10}
    )
    
    if response.status_code != 200:
        print(f"❌ Failed to fetch donation history: {response.status_code}")
        print(f"Response: {response.text}")
        return
    
    data = response.json()
    donations = data.get("donations", [])
    
    print(f"✅ Retrieved {len(donations)} donations")
    
    # Check for recurring donations
    recurring_count = 0
    for donation in donations:
        if donation.get("is_recurring"):
            recurring_count += 1
            print(f"\n📋 Recurring Donation Found:")
            print(f"   ID: {donation['id']}")
            print(f"   NGO: {donation.get('ngo', {}).get('name', 'Unknown')}")
            print(f"   Amount: ₹{donation['amount']}")
            print(f"   Status: {donation['status']}")
            print(f"   Is Recurring: {donation['is_recurring']}")
            print(f"   Next Payment Date: {donation.get('next_payment_date', 'N/A')}")
            print(f"   Recurring Donation ID: {donation.get('recurring_donation_id', 'N/A')}")
    
    if recurring_count == 0:
        print("\nℹ️  No recurring donations found in history")
        print("   This is normal if you haven't set up any recurring donations")
    else:
        print(f"\n✅ Found {recurring_count} recurring donation(s)")
    
    # Display sample donation structure
    if donations:
        print("\n" + "=" * 60)
        print("Sample Donation Structure:")
        print("=" * 60)
        print(json.dumps(donations[0], indent=2))
    
    print("\n" + "=" * 60)
    print("Test Complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_donation_history_with_recurring()
