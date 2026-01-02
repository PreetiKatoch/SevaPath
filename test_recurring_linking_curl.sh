#!/bin/bash

BASE_URL="http://localhost:8000"

echo "🔵 Step 1: Login to get token..."
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/donor/login" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+919999999999",
    "password": "password123"
  }')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
DONOR_ID=$(echo $LOGIN_RESPONSE | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "❌ Login failed: $LOGIN_RESPONSE"
  exit 1
fi

echo "✅ Logged in as donor: $DONOR_ID"

echo ""
echo "🔵 Step 2: Creating recurring donation setup..."
RECURRING_RESPONSE=$(curl -s -X POST "$BASE_URL/api/donations/recurring" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d "{
    \"donor_id\": \"$DONOR_ID\",
    \"ngo_id\": \"a94a1e54-c324-4aef-ae46-4b245e104637\",
    \"amount\": 99,
    \"currency\": \"INR\",
    \"frequency\": \"monthly\",
    \"payment_method\": \"upi_vpa\"
  }")

RECURRING_ID=$(echo $RECURRING_RESPONSE | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)

if [ -z "$RECURRING_ID" ]; then
  echo "❌ Failed to create recurring setup: $RECURRING_RESPONSE"
  exit 1
fi

echo "✅ Recurring setup created: $RECURRING_ID"

echo ""
echo "🔵 Step 3: Creating initial donation linked to recurring setup..."
echo "   🔗 Passing recurring_donation_id: $RECURRING_ID"

DONATION_RESPONSE=$(curl -s -X POST "$BASE_URL/api/donations/one-time" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d "{
    \"donor_id\": \"$DONOR_ID\",
    \"ngo_id\": \"a94a1e54-c324-4aef-ae46-4b245e104637\",
    \"amount\": 99,
    \"currency\": \"INR\",
    \"payment_method\": \"upi_vpa\",
    \"recurring_donation_id\": \"$RECURRING_ID\"
  }")

DONATION_ID=$(echo $DONATION_RESPONSE | grep -o '"donation_id":"[^"]*"' | cut -d'"' -f4)

if [ -z "$DONATION_ID" ]; then
  echo "❌ Failed to create donation: $DONATION_RESPONSE"
  exit 1
fi

echo "✅ Initial donation created: $DONATION_ID"

echo ""
echo "🔵 Step 4: Checking backend logs for debug messages..."
echo "Looking for 🔍 debug logs..."
docker logs ngo-backend --tail 100 | grep "🔍"

echo ""
echo "🔵 Step 5: Checking donation in database..."
docker exec ngo-backend python -c "from src.database import SessionLocal; from src.models.donation import Donation; db = SessionLocal(); d = db.query(Donation).filter(Donation.id == '$DONATION_ID').first(); print(f'Donation ID: {d.id}'); print(f'recurring_donation_id: {d.recurring_donation_id}'); print(f'is_recurring: {d.is_recurring}'); db.close()"

echo ""
echo "✅ Test complete!"
