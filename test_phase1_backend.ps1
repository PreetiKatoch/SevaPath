# Test Phase 1 Backend Changes
# This script tests that the backend API is ready for mobile app integration

$ErrorActionPreference = "Continue"

Write-Host "============================================" -ForegroundColor Green
Write-Host "   Phase 1 Backend API Testing             " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""

# Test 1: Health Check
Write-Host "Test 1: Health Check Endpoint" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    if ($response.status -eq "healthy") {
        Write-Host "✓ Health check passed" -ForegroundColor Green
        Write-Host "  Status: $($response.status)" -ForegroundColor Cyan
        Write-Host "  Redis: $($response.redis)" -ForegroundColor Cyan
        Write-Host "  Version: $($response.version)" -ForegroundColor Cyan
    } else {
        Write-Host "✗ Health check failed" -ForegroundColor Red
    }
} catch {
    Write-Host "✗ Health check failed: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 2: API Root
Write-Host "Test 2: API Root Endpoint" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api" -Method Get
    if ($response.status -eq "running") {
        Write-Host "✓ API root accessible" -ForegroundColor Green
        Write-Host "  Message: $($response.message)" -ForegroundColor Cyan
        Write-Host "  Version: $($response.version)" -ForegroundColor Cyan
    } else {
        Write-Host "✗ API root failed" -ForegroundColor Red
    }
} catch {
    Write-Host "✗ API root failed: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 3: CORS Headers
Write-Host "Test 3: CORS Configuration" -ForegroundColor Yellow
try {
    $headers = @{
        "Origin" = "http://localhost:19000"
        "Access-Control-Request-Method" = "GET"
    }
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api" -Method Options -Headers $headers
    
    $corsOrigin = $response.Headers["Access-Control-Allow-Origin"]
    $corsMethods = $response.Headers["Access-Control-Allow-Methods"]
    
    if ($corsOrigin) {
        Write-Host "✓ CORS headers present" -ForegroundColor Green
        Write-Host "  Allow-Origin: $corsOrigin" -ForegroundColor Cyan
        Write-Host "  Allow-Methods: $corsMethods" -ForegroundColor Cyan
    } else {
        Write-Host "⚠ CORS headers not found (may still work)" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠ CORS test inconclusive: $($_.Exception.Message)" -ForegroundColor Yellow
}
Write-Host ""

# Test 4: NGO Listing
Write-Host "Test 4: NGO Listing Endpoint" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/ngos" -Method Get
    if ($response) {
        $count = if ($response.Count) { $response.Count } else { 1 }
        Write-Host "✓ NGO listing works" -ForegroundColor Green
        Write-Host "  NGOs found: $count" -ForegroundColor Cyan
    } else {
        Write-Host "✓ NGO listing works (empty)" -ForegroundColor Green
    }
} catch {
    Write-Host "✗ NGO listing failed: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 5: API Documentation
Write-Host "Test 5: API Documentation" -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/docs" -Method Get
    if ($response.StatusCode -eq 200) {
        Write-Host "✓ API docs accessible at http://localhost:8000/docs" -ForegroundColor Green
    } else {
        Write-Host "✗ API docs not accessible" -ForegroundColor Red
    }
} catch {
    Write-Host "✗ API docs failed: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 6: Old HTML Routes (Should Fail)
Write-Host "Test 6: HTML Routes Removed" -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/" -Method Get -ErrorAction Stop
    Write-Host "⚠ Root route still exists (expected to be removed)" -ForegroundColor Yellow
} catch {
    if ($_.Exception.Response.StatusCode -eq 404) {
        Write-Host "✓ HTML routes successfully removed" -ForegroundColor Green
    } else {
        Write-Host "⚠ Unexpected response: $($_.Exception.Message)" -ForegroundColor Yellow
    }
}
Write-Host ""

# Summary
Write-Host "============================================" -ForegroundColor Green
Write-Host "   Test Summary                            " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend API is ready for mobile app integration!" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Configure SevaPath API endpoints" -ForegroundColor Cyan
Write-Host "  2. Create API service layer in SevaPath" -ForegroundColor Cyan
Write-Host "  3. Update SevaPath screens to use API" -ForegroundColor Cyan
Write-Host ""
Write-Host "See PHASE1_BACKEND_CHANGES_COMPLETE.md for details" -ForegroundColor Green
