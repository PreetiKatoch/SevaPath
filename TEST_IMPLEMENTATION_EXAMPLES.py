"""
Test Implementation Examples for NGO Donation Platform

This file provides ready-to-use test examples that you can copy
and adapt for your test suite.
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime, date, timedelta
import uuid

# ============================================================================
# 1. SECURITY TESTS - SQL Injection
# ============================================================================

class TestSQLInjection:
    """Test SQL injection vulnerabilities"""
    
    @pytest.mark.parametrize("malicious_input", [
        "' OR '1'='1",
        "'; DROP TABLE donors; --",
        "' UNION SELECT * FROM donors--",
        "admin'--",
        "' OR 1=1--",
    ])
    def test_login_sql_injection(self, client, malicious_input):
        """
        Test ID: SEC-INPUT-001
        Test SQL injection in login endpoint
        """
        response = client.post("/auth/donor/login", json={
            "phone_number": malicious_input,
            "password": "password123"
        })
        
        # Should return 401 or 400, not 200 or 500
        assert response.status_code in [400, 401, 422]
        assert "error" in response.json() or "detail" in response.json()
    
    def test_search_sql_injection(self, client):
        """
        Test ID: SEC-INPUT-001-B
        Test SQL injection in search endpoint
        """
        malicious_query = "'; DROP TABLE ngos; --"
        response = client.get(f"/search/ngos?text={malicious_query}")
        
        # Should handle gracefully
        assert response.status_code in [200, 400]
        # Database should still exist
        response2 = client.get("/search/ngos?text=test")
        assert response2.status_code == 200


# ============================================================================
# 2. SECURITY TESTS - XSS (Cross-Site Scripting)
# ============================================================================

class TestXSS:
    """Test XSS vulnerabilities"""
    
    @pytest.mark.parametrize("xss_payload", [
        "<script>alert('XSS')</script>",
        "<img src=x onerror=alert('XSS')>",
        "<svg onload=alert('XSS')>",
        "javascript:alert('XSS')",
        "<iframe src='javascript:alert(\"XSS\")'></iframe>",
    ])
    def test_registration_xss(self, client, xss_payload):
        """
        Test ID: SEC-INPUT-002
        Test XSS in registration fields
        """
        response = client.post("/donors/register", json={
            "name": xss_payload,
            "email": "test@example.com",
            "phone_number": "+919876543210",
            "password": "SecurePass123!",
            "pan": "ABCDE1234F",
            "aadhaar": "123456789012",
            "address": "Test Address"
        })
        
        # Should either reject or sanitize
        if response.status_code == 200:
            # If accepted, verify it's sanitized
            donor_data = response.json()
            assert "<script>" not in donor_data.get("name", "")
            assert "javascript:" not in donor_data.get("name", "")


# ============================================================================
# 3. AUTHENTICATION TESTS - Edge Cases
# ============================================================================

class TestAuthenticationEdgeCases:
    """Test authentication edge cases"""
    
    def test_login_with_expired_token(self, client, donor):
        """
        Test ID: AUTH-EDGE-008
        Test login with expired JWT token
        """
        # Create an expired token (mock or use actual expired token)
        expired_token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.expired"
        
        response = client.get(
            "/donors/me",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
        
        assert response.status_code == 401
        assert "expired" in response.json().get("detail", "").lower()
    
    def test_concurrent_login_attempts(self, client, donor):
        """
        Test ID: AUTH-EDGE-007
        Test concurrent login from multiple devices
        """
        import concurrent.futures
        
        def login_attempt():
            return client.post("/auth/donor/login", json={
                "phone_number": donor.phone_number,
                "password": "correct_password"
            })
        
        # Simulate 10 concurrent logins
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(login_attempt) for _ in range(10)]
            results = [f.result() for f in futures]
        
        # All should succeed or handle gracefully
        for response in results:
            assert response.status_code in [200, 429]  # 429 = rate limited
    
    def test_password_with_unicode_characters(self, client):
        """
        Test ID: AUTH-EDGE-006
        Test registration with Unicode characters
        """
        response = client.post("/donors/register", json={
            "name": "Test 测试 テスト",
            "email": "unicode@example.com",
            "phone_number": "+919876543210",
            "password": "Pass123!测试",
            "pan": "ABCDE1234F",
            "aadhaar": "123456789012",
            "address": "Address with émojis 🎉"
        })
        
        # Should handle Unicode properly
        assert response.status_code in [200, 201]


# ============================================================================
# 4. DONATION TESTS - Edge Cases
# ============================================================================

class TestDonationEdgeCases:
    """Test donation edge cases"""
    
    @pytest.mark.parametrize("amount,expected_status", [
        (0, 400),           # Zero amount
        (-100, 400),        # Negative amount
        (0.001, 400),       # Too small
        (1, 200),           # Minimum valid
        (10000000, 200),    # Maximum valid
        (10000001, 400),    # Above maximum
        (100.567, 200),     # Decimal precision
    ])
    def test_donation_amount_validation(self, client, donor, ngo, amount, expected_status):
        """
        Test ID: DON-001 to DON-005
        Test donation amount edge cases
        """
        # Login first
        login_response = client.post("/auth/donor/login", json={
            "phone_number": donor.phone_number,
            "password": "test_password"
        })
        token = login_response.json()["access_token"]
        
        # Create donation
        response = client.post(
            "/api/donations/one-time",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "ngo_id": ngo.id,
                "amount": amount,
                "currency": "INR",
                "payment_method": "UPI_VPA",
                "is_anonymous": False
            }
        )
        
        assert response.status_code == expected_status
    
    def test_donation_to_nonexistent_ngo(self, client, donor):
        """
        Test ID: DON-006
        Test donation to non-existent NGO
        """
        fake_ngo_id = str(uuid.uuid4())
        
        response = client.post(
            "/api/donations/one-time",
            headers={"Authorization": f"Bearer {donor.token}"},
            json={
                "ngo_id": fake_ngo_id,
                "amount": 1000,
                "currency": "INR",
                "payment_method": "UPI_VPA"
            }
        )
        
        assert response.status_code == 404
        assert "not found" in response.json().get("detail", "").lower()


# ============================================================================
# 5. RECURRING DONATION TESTS - Edge Cases
# ============================================================================

class TestRecurringDonationEdgeCases:
    """Test recurring donation edge cases"""
    
    def test_recurring_with_day_31_in_february(self, client, donor, ngo):
        """
        Test ID: DON-REC-001
        Test recurring donation on day 31 for February
        """
        response = client.post(
            "/api/donations/recurring",
            headers={"Authorization": f"Bearer {donor.token}"},
            json={
                "ngo_id": ngo.id,
                "amount": 1000,
                "currency": "INR",
                "frequency": "monthly",
                "payment_method": "UPI_VPA",
                "scheduling_type": "day_of_month",
                "scheduling_config": {
                    "days_of_month": [31]
                }
            }
        )
        
        # Should handle gracefully (skip Feb or use last day)
        assert response.status_code == 200
        
        # Verify next payment date logic
        recurring = response.json()
        next_date = datetime.fromisoformat(recurring["next_payment_date"])
        
        # If next month is Feb, should be 28 or 29
        if next_date.month == 2:
            assert next_date.day in [28, 29]
    
    def test_recurring_with_past_start_date(self, client, donor, ngo):
        """
        Test ID: DON-REC-002
        Test recurring donation with past start date
        """
        past_date = (datetime.now() - timedelta(days=30)).date()
        
        response = client.post(
            "/api/donations/recurring",
            headers={"Authorization": f"Bearer {donor.token}"},
            json={
                "ngo_id": ngo.id,
                "amount": 1000,
                "frequency": "monthly",
                "payment_method": "UPI_VPA",
                "next_payment_date": past_date.isoformat()
            }
        )
        
        # Should reject or adjust to future date
        assert response.status_code in [400, 200]
        
        if response.status_code == 200:
            # If accepted, next_payment_date should be in future
            recurring = response.json()
            next_date = datetime.fromisoformat(recurring["next_payment_date"]).date()
            assert next_date >= date.today()


# ============================================================================
# 6. PAYMENT TESTS - Failure Scenarios
# ============================================================================

class TestPaymentFailures:
    """Test payment failure scenarios"""
    
    def test_payment_timeout(self, client, donor, ngo):
        """
        Test ID: PAY-003
        Test payment timeout scenario
        """
        # Create donation
        donation_response = client.post(
            "/api/donations/one-time",
            headers={"Authorization": f"Bearer {donor.token}"},
            json={
                "ngo_id": ngo.id,
                "amount": 1000,
                "payment_method": "UPI_VPA"
            }
        )
        donation_id = donation_response.json()["id"]
        
        # Simulate timeout by not confirming payment
        # Wait for session expiry (30 minutes in production, shorter in test)
        import time
        time.sleep(2)  # Simulate timeout
        
        # Check donation status
        status_response = client.get(
            f"/api/donations/{donation_id}",
            headers={"Authorization": f"Bearer {donor.token}"}
        )
        
        # Should still be pending or failed
        assert status_response.json()["status"] in ["pending", "failed"]
    
    def test_duplicate_webhook_delivery(self, client, donation):
        """
        Test ID: PAY-005
        Test duplicate webhook delivery (idempotency)
        """
        webhook_payload = {
            "event": "payment.captured",
            "payload": {
                "payment": {
                    "entity": {
                        "id": "pay_test123",
                        "order_id": donation.transaction_id,
                        "amount": 100000,  # Amount in paise
                        "status": "captured"
                    }
                }
            }
        }
        
        # Send webhook twice
        response1 = client.post("/api/payments/webhook", json=webhook_payload)
        response2 = client.post("/api/payments/webhook", json=webhook_payload)
        
        # Both should succeed (idempotent)
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        # Donation should only be updated once
        donation_response = client.get(f"/api/donations/{donation.id}")
        assert donation_response.json()["status"] == "completed"


# ============================================================================
# 7. VEDIC ASTROLOGY TESTS - Edge Cases
# ============================================================================

class TestVedicAstrologyEdgeCases:
    """Test Vedic astrology edge cases"""
    
    def test_birth_details_with_future_date(self, client, donor):
        """
        Test ID: VEDIC-003
        Test birth details with future date
        """
        future_date = (datetime.now() + timedelta(days=365)).date()
        
        response = client.put(
            "/donors/me/birth-details",
            headers={"Authorization": f"Bearer {donor.token}"},
            json={
                "date_of_birth": future_date.isoformat(),
                "time_of_birth": "12:00:00",
                "place_of_birth": "Mumbai, India"
            }
        )
        
        # Should reject future birth date
        assert response.status_code == 400
        assert "future" in response.json().get("detail", "").lower()
    
    def test_birth_details_very_old_person(self, client, donor):
        """
        Test ID: VEDIC-004
        Test birth details for person > 150 years old
        """
        very_old_date = date(1850, 1, 1)
        
        response = client.put(
            "/donors/me/birth-details",
            headers={"Authorization": f"Bearer {donor.token}"},
            json={
                "date_of_birth": very_old_date.isoformat(),
                "time_of_birth": "12:00:00",
                "place_of_birth": "Mumbai, India"
            }
        )
        
        # Should reject or handle gracefully
        assert response.status_code in [400, 200]
    
    @pytest.mark.parametrize("planet", [
        "Sun", "Moon", "Mars", "Mercury", "Jupiter", 
        "Venus", "Saturn", "Rahu", "Ketu"
    ])
    def test_remedies_for_all_planets(self, client, planet):
        """
        Test ID: VEDIC-DASHA-001
        Test remedy retrieval for all 9 planets
        """
        response = client.get(f"/api/dasha/planets/{planet}/remedies")
        
        assert response.status_code == 200
        remedies = response.json()
        assert len(remedies) > 0
        
        # Verify remedy structure
        for remedy in remedies:
            assert "name" in remedy
            assert "quantity" in remedy
            assert "unit" in remedy
            assert "base_price_inr" in remedy


# ============================================================================
# 8. PERFORMANCE TESTS - Load Testing with Locust
# ============================================================================

"""
Create this as tests/performance/locustfile.py

from locust import HttpUser, task, between
import random

class DonorUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        # Login
        response = self.client.post("/auth/donor/login", json={
            "phone_number": "+919876543210",
            "password": "test_password"
        })
        self.token = response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    @task(3)
    def search_ngos(self):
        self.client.get("/search/ngos?text=education")
    
    @task(2)
    def view_ngo_details(self):
        # Assume we have NGO IDs
        ngo_id = "test-ngo-id"
        self.client.get(f"/ngo/{ngo_id}")
    
    @task(1)
    def create_donation(self):
        self.client.post(
            "/api/donations/one-time",
            headers=self.headers,
            json={
                "ngo_id": "test-ngo-id",
                "amount": random.randint(100, 10000),
                "payment_method": "UPI_VPA"
            }
        )
    
    @task(1)
    def view_donation_history(self):
        self.client.get("/api/donations", headers=self.headers)

# Run with: locust -f locustfile.py --host=http://localhost:8000
"""


# ============================================================================
# 9. CONCURRENCY TESTS - Race Conditions
# ============================================================================

class TestConcurrency:
    """Test concurrency and race conditions"""
    
    def test_concurrent_donations_same_ngo(self, client, donor, ngo):
        """
        Test ID: CONC-001
        Test concurrent donations to same NGO
        """
        import concurrent.futures
        
        def create_donation():
            return client.post(
                "/api/donations/one-time",
                headers={"Authorization": f"Bearer {donor.token}"},
                json={
                    "ngo_id": ngo.id,
                    "amount": 1000,
                    "payment_method": "UPI_VPA"
                }
            )
        
        # Create 10 concurrent donations
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(create_donation) for _ in range(10)]
            results = [f.result() for f in futures]
        
        # All should succeed
        success_count = sum(1 for r in results if r.status_code == 200)
        assert success_count == 10
        
        # Verify all donations were created
        history_response = client.get(
            "/api/donations",
            headers={"Authorization": f"Bearer {donor.token}"}
        )
        donations = history_response.json()["donations"]
        assert len(donations) >= 10


# ============================================================================
# 10. ERROR HANDLING TESTS
# ============================================================================

class TestErrorHandling:
    """Test error handling and recovery"""
    
    def test_database_connection_failure(self, client, monkeypatch):
        """
        Test ID: ERROR-DB-001
        Test database connection failure handling
        """
        # Mock database connection failure
        def mock_db_error(*args, **kwargs):
            raise Exception("Database connection failed")
        
        # This would require mocking the database connection
        # Implementation depends on your database setup
        pass
    
    def test_redis_unavailable(self, client, monkeypatch):
        """
        Test ID: ERROR-EXT-004
        Test Redis cache unavailable
        """
        # Mock Redis unavailable
        # Application should still work (degraded mode)
        pass
    
    def test_external_api_timeout(self, client, monkeypatch):
        """
        Test ID: ERROR-EXT-001
        Test external API timeout (Razorpay)
        """
        import requests
        
        def mock_timeout(*args, **kwargs):
            raise requests.Timeout("Request timed out")
        
        # Mock Razorpay API call
        monkeypatch.setattr("requests.post", mock_timeout)
        
        # Try to create payment
        response = client.post("/api/payments/initiate/donation-id")
        
        # Should handle gracefully
        assert response.status_code in [500, 503]
        assert "timeout" in response.json().get("detail", "").lower()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_test_donor(db_session):
    """Helper to create test donor"""
    from src.models.donor import Donor
    import uuid
    
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        address="Test Address",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True
    )
    donor.email = "test@example.com"
    donor.phone_number = "+919876543210"
    donor.pan = "ABCDE1234F"
    donor.aadhaar = "123456789012"
    
    db_session.add(donor)
    db_session.commit()
    return donor


def create_test_ngo(db_session):
    """Helper to create test NGO"""
    from src.models.ngo import NGO, NGOStatus
    import uuid
    
    ngo = NGO(
        id=str(uuid.uuid4()),
        name="Test NGO",
        registration_number="TEST123",
        pan="TESTNGO123",
        email="ngo@test.com",
        phone_number="+919876543210",
        address="Test Address",
        city="Mumbai",
        state="Maharashtra",
        causes=["Education"],
        bank_account={"account_number": "123456789", "ifsc": "SBIN0001234"},
        status=NGOStatus.APPROVED
    )
    
    db_session.add(ngo)
    db_session.commit()
    return ngo


# ============================================================================
# PYTEST CONFIGURATION
# ============================================================================

"""
Add to conftest.py:

@pytest.fixture
def donor(db_session):
    return create_test_donor(db_session)

@pytest.fixture
def ngo(db_session):
    return create_test_ngo(db_session)

@pytest.fixture
def authenticated_client(client, donor):
    # Login and return client with token
    response = client.post("/auth/donor/login", json={
        "phone_number": donor.phone_number,
        "password": "test_password"
    })
    token = response.json()["access_token"]
    client.headers = {"Authorization": f"Bearer {token}"}
    return client
"""
