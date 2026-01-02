"""Test recurring donation linking with debug logs"""
import requests
import json

BASE_URL = "http://localhost:8000"

# Login to get token
login_response = requests.post(
    f"{BASE_URL}/auth/donor/login",
    json={
        "phone_number": "+919999999999",
        "password": "password123"
    }
)

if login_response.status_code != 200:
    print(f"❌ Login failed: {login_response.text}")
    exit(1)

token = login_response.json()["access_token"]
donor_id = login_response.json()["donor"]["id"]
headers = {"Authorization": f"Bearer {token}"}

print(f"✅ Logged in as donor: {donor_id}")

# Step 1: Create recurring donation setup
print("\n🔵 Step 1: Creating recurring donation setup...")
recurring_response = requests.post(
    f"{BASE_URL}/api/donations/recurring",
    headers=headers,
    json={
        "donor_id": donor_id,
        "ngo_id": "a94a1e54-c324-4aef-ae46-4b245e104637",  # Mountain Village Development
        "amount": 99,
        "currency": "INR",
        "frequency": "monthly",
        "payment_method": "upi_vpa"
    }
)

if recurring_response.status_code != 200:
    print(f"❌ Failed to create recurring setup: {recurring_response.text}")
    exit(1)

recurring_data = recurring_response.json()
recurring_id = recurring_data["id"]
print(f"✅ Recurring setup created: {recurring_id}")
print(f"   Amount: ₹{recurring_data['amount']}")
print(f"   Next payment: {recurring_data['next_payment_date']}")

# Step 2: Create initial donation linked to recurring setup
print(f"\n🔵 Step 2: Creating initial donation linked to recurring setup...")
print(f"   🔗 Passing recurring_donation_id: {recurring_id}")

donation_response = requests.post(
    f"{BASE_URL}/api/donations/one-time",
    headers=headers,
    json={
        "donor_id": donor_id,
        "ngo_id": "a94a1e54-c324-4aef-ae46-4b245e104637",
        "amount": 99,
        "currency": "INR",
        "payment_method": "upi_vpa",
        "recurring_donation_id": recurring_id  # 🔗 Link to recurring setup
    }
)

if donation_response.status_code != 200:
    print(f"❌ Failed to create donation: {donation_response.text}")
    exit(1)

donation_data = donation_response.json()
donation_id = donation_data["donation_id"]
print(f"✅ Initial donation created: {donation_id}")

# Step 3: Check the donation in database
print(f"\n🔵 Step 3: Checking donation in database...")
print("Run this command to check:")
print(f"docker exec ngo-backend python -c \"from src.database import SessionLocal; from src.models.donation import Donation; db = SessionLocal(); d = db.query(Donation).filter(Donation.id == '{donation_id}').first(); print(f'recurring_donation_id: {{d.recurring_donation_id}}'); print(f'is_recurring: {{d.is_recurring}}'); db.close()\"")

print("\n✅ Test complete! Check backend logs for debug messages:")
print("docker logs ngo-backend --tail 50 | grep '🔍'")
