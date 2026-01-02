#!/bin/bash

echo "=== Testing Donor Registration ==="
curl -s -X POST http://localhost:8000/donors/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Donor",
    "email": "donor@test.com",
    "phone_number": "+919999999999",
    "password": "Test123#",
    "pan": "ABCDE1234F",
    "aadhaar": "123456789012"
  }' | python -m json.tool

echo ""
echo "=== Testing NGO Registration ==="
curl -s -X POST http://localhost:8000/ngo/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test NGO",
    "registration_number": "REG123456",
    "pan": "ABCDE1234F",
    "email": "ngo@test.com",
    "phone_number": "+919888888888",
    "password": "TestNGO123#",
    "address": "123 Test St",
    "city": "Mumbai",
    "state": "Maharashtra",
    "causes": ["Education"],
    "bank_account": {
      "account_number": "1234567890",
      "ifsc_code": "SBIN0001234",
      "account_holder_name": "Test NGO",
      "bank_name": "State Bank of India",
      "branch_name": "Mumbai Main Branch"
    }
  }' | python -m json.tool

echo ""
echo "=== Testing NGO Login ==="
curl -s -X POST http://localhost:8000/auth/ngo/login \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+919888888888",
    "password": "TestNGO123#"
  }' | python -m json.tool

echo ""
echo "=== Testing Donor Login ==="
curl -s -X POST http://localhost:8000/auth/donor/login \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+919999999999",
    "password": "Test123#"
  }' | python -m json.tool
