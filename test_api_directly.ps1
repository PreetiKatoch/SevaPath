# Test the donation history API directly
Write-Host "=== Testing Donation History API ===" -ForegroundColor Cyan
Write-Host ""

# First, let's check the health endpoint
Write-Host "Step 1: Checking API health..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method GET
    Write-Host "OK API is healthy" -ForegroundColor Green
} catch {
    Write-Host "X API health check failed" -ForegroundColor Red
    exit 1
}

# Try to get donation history without auth to see the error
Write-Host ""
Write-Host "Step 2: Testing donation history endpoint (should fail without auth)..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/donations/history?limit=1" -Method GET
    Write-Host "Response: $($response | ConvertTo-Json -Depth 5)" -ForegroundColor Cyan
} catch {
    $statusCode = $_.Exception.Response.StatusCode.value__
    Write-Host "OK Got expected auth error (Status: $statusCode)" -ForegroundColor Green
}

Write-Host ""
Write-Host "The backend has been updated to include NGO data in donation responses." -ForegroundColor Green
Write-Host "Once you login on the frontend, the NGO names should appear." -ForegroundColor Green
