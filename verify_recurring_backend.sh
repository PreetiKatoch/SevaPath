#!/bin/bash

echo "=========================================="
echo "Verifying Recurring Display Backend Changes"
echo "=========================================="

# Check if running in Docker
if [ -f /.dockerenv ]; then
    echo "✅ Running inside Docker container"
else
    echo "⚠️  Not running in Docker - using docker exec"
    DOCKER_PREFIX="docker exec ngo-backend"
fi

echo ""
echo "1. Checking if donation_service.py has recurring_donation eager loading..."
if $DOCKER_PREFIX grep -q "joinedload(Donation.recurring_donation)" src/services/donation_service.py 2>/dev/null; then
    echo "✅ Found recurring_donation eager loading in donation_service.py"
else
    echo "❌ Missing recurring_donation eager loading in donation_service.py"
fi

echo ""
echo "2. Checking if donation.py includes next_payment_date in response..."
if $DOCKER_PREFIX grep -q "next_payment_date" src/api/donation.py 2>/dev/null; then
    echo "✅ Found next_payment_date handling in donation.py"
else
    echo "❌ Missing next_payment_date handling in donation.py"
fi

echo ""
echo "3. Checking if DonationResponse schema has recurring fields..."
if $DOCKER_PREFIX grep -q "recurring_donation_id" src/schemas/donation.py 2>/dev/null; then
    echo "✅ Found recurring_donation_id in DonationResponse schema"
else
    echo "❌ Missing recurring_donation_id in DonationResponse schema"
fi

if $DOCKER_PREFIX grep -q "next_payment_date.*Optional.*date.*Field" src/schemas/donation.py 2>/dev/null; then
    echo "✅ Found next_payment_date in DonationResponse schema"
else
    echo "❌ Missing next_payment_date in DonationResponse schema"
fi

echo ""
echo "=========================================="
echo "Verification Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Restart the backend: docker restart ngo-backend"
echo "2. Test the API endpoint: python test_recurring_display.py"
echo "3. Check the frontend: http://localhost:8081/history"
