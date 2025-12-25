#!/usr/bin/env python
"""
Test NGO routes
"""
import requests

BASE_URL = "http://localhost:8000"

routes = [
    "/ngo",
    "/ngo/register",
    "/ngo/login",
    "/ngo/dashboard",
    "/ngo/campaigns",
    "/ngo/analytics",
    "/ngo/documents"
]

print("Testing NGO Routes...")
print("=" * 60)

for route in routes:
    try:
        response = requests.get(f"{BASE_URL}{route}")
        status = "✓" if response.status_code == 200 else "✗"
        print(f"{status} {route:30} - Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   Error: {response.text[:100]}")
    except requests.exceptions.ConnectionError:
        print(f"✗ {route:30} - Server not running")
        break
    except Exception as e:
        print(f"✗ {route:30} - Error: {e}")

print("=" * 60)
