# Rebuild and Test Script
# Rebuilds Docker containers and runs E2E tests

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "REBUILD AND TEST SCRIPT" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Step 1: Stop containers
Write-Host "[1/6] Stopping containers..." -ForegroundColor Yellow
docker-compose down
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to stop containers" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Containers stopped`n" -ForegroundColor Green

# Step 2: Rebuild backend
Write-Host "[2/6] Rebuilding backend image..." -ForegroundColor Yellow
docker-compose build backend
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to rebuild backend" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Backend rebuilt`n" -ForegroundColor Green

# Step 3: Start containers
Write-Host "[3/6] Starting containers..." -ForegroundColor Yellow
docker-compose up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to start containers" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Containers started`n" -ForegroundColor Green

# Step 4: Wait for startup
Write-Host "[4/6] Waiting for backend startup (30 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 30
Write-Host "✓ Startup complete`n" -ForegroundColor Green

# Step 5: Run tests
Write-Host "[5/6] Running E2E tests..." -ForegroundColor Yellow
python test_e2e_complete.py
$testExitCode = $LASTEXITCODE

# Step 6: Show logs
Write-Host "`n[6/6] Recent backend logs:" -ForegroundColor Yellow
Write-Host "----------------------------------------" -ForegroundColor Gray
docker-compose logs --tail=50 backend
Write-Host "----------------------------------------`n" -ForegroundColor Gray

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "SUMMARY" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

if ($testExitCode -eq 0) {
    Write-Host "✓ ALL TESTS PASSED!" -ForegroundColor Green
    Write-Host "`nNext steps:" -ForegroundColor Cyan
    Write-Host "  1. Test frontend: cd SevaPath && npm start" -ForegroundColor White
    Write-Host "  2. View trace logs: docker-compose logs -f backend" -ForegroundColor White
} else {
    Write-Host "✗ SOME TESTS FAILED" -ForegroundColor Red
    Write-Host "`nTroubleshooting:" -ForegroundColor Cyan
    Write-Host "  1. Check logs: docker-compose logs backend" -ForegroundColor White
    Write-Host "  2. Verify test donor exists" -ForegroundColor White
    Write-Host "  3. Check .env configuration" -ForegroundColor White
}

Write-Host ""
exit $testExitCode
