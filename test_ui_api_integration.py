"""
Integration test to verify UI and API work together
"""
import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.database import get_db, Base, engine
from sqlalchemy.orm import Session
import os

# Create test client
client = TestClient(app)


def test_static_files_accessible():
    """Test that static files are accessible"""
    print("\n=== Testing Static Files ===")
    
    # Test CSS file
    response = client.get("/static/css/main.css")
    assert response.status_code == 200, f"CSS file not accessible: {response.status_code}"
    assert "text/css" in response.headers.get("content-type", "")
    print("✓ CSS file accessible")
    
    # Test JS files
    response = client.get("/static/js/api.js")
    assert response.status_code == 200, f"API JS file not accessible: {response.status_code}"
    print("✓ API JS file accessible")
    
    response = client.get("/static/js/app.js")
    assert response.status_code == 200, f"App JS file not accessible: {response.status_code}"
    print("✓ App JS file accessible")


def test_html_pages_accessible():
    """Test that all HTML pages are accessible"""
    print("\n=== Testing HTML Pages ===")
    
    pages = [
        ("/", "Home page"),
        ("/register", "Register page"),
        ("/login", "Login page"),
        ("/search", "Search page"),
        ("/dashboard", "Dashboard page"),
        ("/donate", "Donate page"),
        ("/recurring", "Recurring page"),
        ("/receipts", "Receipts page"),
        ("/privacy", "Privacy page"),
    ]
    
    for path, name in pages:
        response = client.get(path)
        assert response.status_code == 200, f"{name} not accessible: {response.status_code}"
        assert "text/html" in response.headers.get("content-type", "")
        print(f"✓ {name} accessible")


def test_api_endpoints_exist():
    """Test that API endpoints exist and return proper responses"""
    print("\n=== Testing API Endpoints ===")
    
    # Test health endpoint
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"
    print("✓ Health endpoint working")
    
    # Test API root
    response = client.get("/api")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    print("✓ API root endpoint working")


def test_api_routes_registered():
    """Test that all API routes are registered"""
    print("\n=== Testing API Routes Registration ===")
    
    # Get all routes
    routes = [route.path for route in app.routes]
    
    required_prefixes = [
        "/auth",
        "/donors",
        "/ngos",
        "/ratings",
        "/search",
        "/fraud",
        "/payments",
        "/donations",
        "/receipts",
        "/campaigns",
        "/analytics",
    ]
    
    for prefix in required_prefixes:
        matching_routes = [r for r in routes if r.startswith(prefix)]
        assert len(matching_routes) > 0, f"No routes found for prefix: {prefix}"
        print(f"✓ Routes registered for {prefix} ({len(matching_routes)} routes)")


def test_cors_configured():
    """Test that CORS is properly configured"""
    print("\n=== Testing CORS Configuration ===")
    
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        }
    )
    
    # CORS should allow the request
    assert response.status_code in [200, 204]
    print("✓ CORS configured")


def test_donor_registration_endpoint():
    """Test donor registration endpoint structure"""
    print("\n=== Testing Donor Registration Endpoint ===")
    
    # Test with invalid data to check endpoint exists
    response = client.post(
        "/donors/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "phone_number": "+911234567890",
            "password": "testpass123",
            "pan": "ABCDE1234F",
            "aadhaar": "123456789012",
            "address": "Test Address",
            "privacy_settings": {
                "share_contact_with_ngos": False,
                "share_contact_with_third_parties": False,
                "allow_marketing_communications": False
            }
        }
    )
    
    # Should return 422 (validation error) or 201 (success) or 400 (business logic error)
    # Not 404 (endpoint not found)
    assert response.status_code != 404, "Registration endpoint not found"
    print(f"✓ Registration endpoint exists (status: {response.status_code})")


def test_search_endpoint():
    """Test NGO search endpoint"""
    print("\n=== Testing Search Endpoint ===")
    
    response = client.get("/search/ngos")
    
    # Should return 200 or 422, not 404
    assert response.status_code != 404, "Search endpoint not found"
    print(f"✓ Search endpoint exists (status: {response.status_code})")


def test_fraud_verification_endpoints():
    """Test fraud verification endpoints"""
    print("\n=== Testing Fraud Verification Endpoints ===")
    
    # Test QR verification
    response = client.post(
        "/fraud/verify-qr",
        json={"qr_data": "test_qr_code"}
    )
    assert response.status_code != 404, "QR verification endpoint not found"
    print(f"✓ QR verification endpoint exists (status: {response.status_code})")
    
    # Test VPA verification
    response = client.post(
        "/fraud/verify-vpa",
        json={"vpa": "test@upi"}
    )
    assert response.status_code != 404, "VPA verification endpoint not found"
    print(f"✓ VPA verification endpoint exists (status: {response.status_code})")


def main():
    """Run all tests"""
    print("=" * 70)
    print("UI and API Integration Test")
    print("=" * 70)
    
    tests = [
        ("Static Files", test_static_files_accessible),
        ("HTML Pages", test_html_pages_accessible),
        ("API Endpoints", test_api_endpoints_exist),
        ("API Routes", test_api_routes_registered),
        ("CORS", test_cors_configured),
        ("Registration", test_donor_registration_endpoint),
        ("Search", test_search_endpoint),
        ("Fraud Verification", test_fraud_verification_endpoints),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
            print(f"\n✓ {test_name} tests PASSED")
        except AssertionError as e:
            failed += 1
            print(f"\n✗ {test_name} tests FAILED: {e}")
        except Exception as e:
            failed += 1
            print(f"\n✗ {test_name} tests ERROR: {e}")
    
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)
    print(f"Passed: {passed}/{len(tests)}")
    print(f"Failed: {failed}/{len(tests)}")
    print("=" * 70)
    
    if failed == 0:
        print("\n✓ All integration tests passed!")
        print("\nThe UI and API are properly integrated and ready to use.")
        print("\nTo start the server and test manually:")
        print("  python -m src.main")
        print("\nThen open your browser to:")
        print("  http://localhost:8000")
        return 0
    else:
        print(f"\n✗ {failed} test(s) failed. Please review the errors above.")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
