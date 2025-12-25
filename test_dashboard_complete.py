"""
Complete test for dashboard functionality
Tests both donations and recurring donations endpoints
"""
import sys
import requests
import json

# Test configuration
BASE_URL = "http://localhost:8000"

def test_dashboard_endpoints():
    """Test all dashboard-related endpoints"""
    print("=" * 60)
    print("DASHBOARD ENDPOINT TESTING")
    print("=" * 60)
    
    # You'll need to login first and get a token
    print("\n⚠️  To test the dashboard, you need to:")
    print("1. Login via the UI at http://localhost:8000/login")
    print("2. Open browser console (F12)")
    print("3. Run: localStorage.getItem('auth_token')")
    print("4. Copy the token and paste it below")
    print()
    
    token = input("Enter your auth token (or press Enter to skip): ").strip()
    
    if not token:
        print("\n⚠️  Skipping live API test")
        print("Testing serialization only...")
        return test_serialization_only()
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print("\n" + "=" * 60)
    print("Testing GET /api/donations")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/api/donations", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ SUCCESS!")
            print(f"  Total donations: {data.get('total_count', 0)}")
            print(f"  Returned: {len(data.get('donations', []))} donations")
            
            if data.get('donations'):
                print(f"\n  Sample donation:")
                donation = data['donations'][0]
                print(f"    - ID: {donation['id'][:8]}...")
                print(f"    - Amount: ₹{donation['amount']}")
                print(f"    - Status: {donation['status']}")
                print(f"    - Created: {donation['created_at']}")
        else:
            print(f"✗ FAILED!")
            print(f"  Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False
    
    print("\n" + "=" * 60)
    print("Testing GET /api/donations/recurring")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/api/donations/recurring", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ SUCCESS!")
            print(f"  Recurring donations: {len(data)}")
            
            if data:
                print(f"\n  Sample recurring donation:")
                recurring = data[0]
                print(f"    - ID: {recurring['id'][:8]}...")
                print(f"    - Amount: ₹{recurring['amount']}")
                print(f"    - Frequency: {recurring['frequency']}")
                print(f"    - Status: {recurring['status']}")
        else:
            print(f"✗ FAILED!")
            print(f"  Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ ALL DASHBOARD ENDPOINTS WORKING!")
    print("=" * 60)
    return True


def test_serialization_only():
    """Test serialization without making API calls"""
    from sqlalchemy.orm import Session
    from src.database import SessionLocal
    from src.models.donation import Donation, RecurringDonation
    from src.schemas.donation import DonationResponse, RecurringDonationResponse
    
    db: Session = SessionLocal()
    
    try:
        # Test donations
        donations = db.query(Donation).limit(5).all()
        print(f"\n✓ Testing {len(donations)} donations...")
        
        for donation in donations:
            try:
                DonationResponse.model_validate(donation)
                print(f"  ✓ Donation {donation.id[:8]}... OK")
            except Exception as e:
                print(f"  ✗ Donation {donation.id[:8]}... FAILED: {e}")
                return False
        
        # Test recurring donations
        recurring = db.query(RecurringDonation).limit(5).all()
        print(f"\n✓ Testing {len(recurring)} recurring donations...")
        
        for rd in recurring:
            try:
                RecurringDonationResponse.model_validate(rd)
                print(f"  ✓ Recurring {rd.id[:8]}... OK")
            except Exception as e:
                print(f"  ✗ Recurring {rd.id[:8]}... FAILED: {e}")
                return False
        
        print("\n✅ ALL SERIALIZATION TESTS PASSED!")
        return True
        
    finally:
        db.close()


if __name__ == "__main__":
    print("\n🔍 Testing Dashboard Functionality...\n")
    
    success = test_dashboard_endpoints()
    
    print("\n" + "=" * 60)
    
    if success:
        print("✅ DASHBOARD TEST COMPLETE")
        print("\nYou can now:")
        print("1. Open http://localhost:8000")
        print("2. Login as any donor")
        print("3. Click 'Dashboard'")
        print("4. See your donations without errors!")
    else:
        print("❌ DASHBOARD TEST FAILED")
        sys.exit(1)
