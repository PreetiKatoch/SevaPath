# Test the API response directly
$loginResponse = Invoke-RestMethod -Uri "http://localhost:8000/auth/donor/login" -Method Post -Body (@{phone_number="9876543210"; password="Test@1234"} | ConvertTo-Json) -ContentType "application/json"

$token = $loginResponse.access_token

$headers = @{
    "Authorization" = "Bearer $token"
}

$historyResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/donations/history?limit=2" -Method Get -Headers $headers

Write-Host "=== API RESPONSE ===" -ForegroundColor Green
$historyResponse | ConvertTo-Json -Depth 10
