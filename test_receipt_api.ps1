# Test Receipt Download API
# This script tests the new receipt download by donation ID endpoint

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Testing Receipt Download by Donation ID" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

$BASE_URL = "http://localhost:8000"
$TEST_PHONE = "+919999999999"
$TEST_PASSWORD = "TestDonor123!"

# Step 1: Login
Write-Host "`n1. Logging in..." -ForegroundColor Yellow
$loginBody = @{
    phone_number = $TEST_PHONE
    password = $TEST_PASSWORD
} | ConvertTo-Json

try {
    $loginResponse = Invoke-RestMethod -Uri "$BASE_URL/auth/donor/login" -Method Post -Body $loginBody -ContentType "application/json"
    $token = $loginResponse.access_token
    Write-Host "✅ Login successful" -ForegroundColor Green
} catch {
    Write-Host "❌ Login failed: $_" -ForegroundColor Red
    exit 1
}

# Step 2: Get donation history
Write-Host "`n2. Fetching donation history..." -ForegroundColor Yellow
$headers = @{
    Authorization = "Bearer $token"
}

try {
    $historyResponse = Invoke-RestMethod -Uri "$BASE_URL/api/donations/history?limit=10" -Method Get -Headers $headers
    $donations = $historyResponse.donations
    
    if ($donations.Count -eq 0) {
        Write-Host "❌ No donations found" -ForegroundColor Red
        exit 1
    }
    
    Write-Host "✅ Found $($donations.Count) donation(s)" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to fetch history: $_" -ForegroundColor Red
    exit 1
}

# Step 3: Find a completed donation
Write-Host "`n3. Finding completed donation..." -ForegroundColor Yellow
$completedDonation = $donations | Where-Object { $_.status -eq "completed" } | Select-Object -First 1

if (-not $completedDonation) {
    Write-Host "❌ No completed donations found" -ForegroundColor Red
    exit 1
}

$donationId = $completedDonation.id
$receiptId = $completedDonation.receipt_id
$amount = $completedDonation.amount
$ngoName = $completedDonation.ngo.name

Write-Host "   Donation ID: $donationId" -ForegroundColor White
Write-Host "   Receipt ID: $(if ($receiptId) { $receiptId } else { 'None (will be generated)' })" -ForegroundColor White
Write-Host "   Amount: ₹$amount" -ForegroundColor White
Write-Host "   NGO: $ngoName" -ForegroundColor White

# Step 4: Download receipt
Write-Host "`n4. Downloading receipt by donation ID..." -ForegroundColor Yellow

try {
    $downloadUrl = "$BASE_URL/api/receipts/donation/$donationId/download"
    $outputFile = "test_receipt_$donationId.pdf"
    
    Invoke-WebRequest -Uri $downloadUrl -Method Get -Headers $headers -OutFile $outputFile
    
    $fileInfo = Get-Item $outputFile
    Write-Host "✅ Receipt downloaded successfully!" -ForegroundColor Green
    Write-Host "   File size: $($fileInfo.Length) bytes" -ForegroundColor White
    Write-Host "   Saved to: $outputFile" -ForegroundColor White
} catch {
    Write-Host "❌ Download failed: $_" -ForegroundColor Red
    Write-Host "   Status: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Red
}

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "Test Complete" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
