# Test recurring donation linking directly

$BASE_URL = "http://localhost:8000"

Write-Host "🔵 Step 1: Login..." -ForegroundColor Cyan
$loginBody = @{
    phone_number = "+919999999999"
    password = "password123"
} | ConvertTo-Json

$loginResponse = Invoke-RestMethod -Uri "$BASE_URL/auth/donor/login" -Method Post -Body $loginBody -ContentType "application/json"
$token = $loginResponse.access_token
$donorId = $loginResponse.donor.id

Write-Host "✅ Logged in as donor: $donorId" -ForegroundColor Green

Write-Host "`n🔵 Step 2: Creating recurring donation setup..." -ForegroundColor Cyan
$recurringBody = @{
    donor_id = $donorId
    ngo_id = "a94a1e54-c324-4aef-ae46-4b245e104637"
    amount = 99
    currency = "INR"
    frequency = "monthly"
    payment_method = "upi_vpa"
} | ConvertTo-Json

$headers = @{
    Authorization = "Bearer $token"
}

$recurringResponse = Invoke-RestMethod -Uri "$BASE_URL/api/donations/recurring" -Method Post -Body $recurringBody -ContentType "application/json" -Headers $headers
$recurringId = $recurringResponse.id

Write-Host "✅ Recurring setup created: $recurringId" -ForegroundColor Green

Write-Host "`n🔵 Step 3: Creating initial donation linked to recurring setup..." -ForegroundColor Cyan
Write-Host "   🔗 Passing recurring_donation_id: $recurringId" -ForegroundColor Yellow

$donationBody = @{
    donor_id = $donorId
    ngo_id = "a94a1e54-c324-4aef-ae46-4b245e104637"
    amount = 99
    currency = "INR"
    payment_method = "upi_vpa"
    recurring_donation_id = $recurringId
} | ConvertTo-Json

Write-Host "Request body:" -ForegroundColor Gray
Write-Host $donationBody -ForegroundColor Gray

$donationResponse = Invoke-RestMethod -Uri "$BASE_URL/api/donations/one-time" -Method Post -Body $donationBody -ContentType "application/json" -Headers $headers
$donationId = $donationResponse.donation_id

Write-Host "✅ Initial donation created: $donationId" -ForegroundColor Green

Write-Host "`n🔵 Step 4: Checking backend logs for debug messages..." -ForegroundColor Cyan
docker logs ngo-backend --tail 100 | Select-String "🔍"

Write-Host "`n🔵 Step 5: Checking donation in database..." -ForegroundColor Cyan
docker exec ngo-backend python check_latest_donation.py

Write-Host "`n✅ Test complete!" -ForegroundColor Green
