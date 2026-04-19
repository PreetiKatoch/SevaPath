#!/usr/bin/env python3
"""
Comprehensive E2E Test Suite
Tests all critical backend APIs used by SevaPath frontend
"""

import requests
import json
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import sys

# Test configuration
BASE_URL = "http://localhost:8000"
TEST_DONOR_PHONE = "+919535600002"
TEST_DONOR_PASSWORD = "Vinay123#"

# ANSI color codes for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


@dataclass
class TestResult:
    test_id: str
    name: str
    passed: bool
    duration: float
    error: Optional[str] = None
    response_data: Any = None


class E2ETestSuite:
    def __init__(self):
        self.results: List[TestResult] = []
        self.auth_token = None
        self.donor_id = None
        self.test_ngo_id = None
        self.test_donation_id = None
        
    def run_all_tests(self):
        """Execute all test cases"""
        print(f"\n{Colors.BOLD}{'=' * 80}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.BLUE}E2E TEST SUITE - STARTING{Colors.END}")
        print(f"{Colors.BOLD}{'=' * 80}{Colors.END}\n")
        print(f"Base URL: {BASE_URL}")
        print(f"Test Donor: {TEST_DONOR_PHONE}")
        print(f"Timestamp: {datetime.now().isoformat()}\n")
        
        # Test categories
        try:
            self.test_health_check()
            self.test_authentication()
            self.test_ngo_operations()
            self.test_donation_creation()
            self.test_history_retrieval()
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}Test suite interrupted by user{Colors.END}")
        except Exception as e:
            print(f"\n{Colors.RED}Fatal error: {e}{Colors.END}")
        
        # Print summary
        self.print_summary()
        
        # Return exit code
        failed = sum(1 for r in self.results if not r.passed)
        sys.exit(0 if failed == 0 else 1)
    
    def test_health_check(self):
        """Test health check endpoint"""
        print(f"\n{Colors.BOLD}[0] HEALTH CHECK{Colors.END}")
        print("-" * 80)
        
        self.run_test(
            "HEALTH-001",
            "Backend Health Check",
            "GET",
            "/health",
            None,
            expected_keys=["status"],
            requires_auth=False
        )
    
    def test_authentication(self):
        """Test authentication flows"""
        print(f"\n{Colors.BOLD}[1] AUTHENTICATION TESTS{Colors.END}")
        print("-" * 80)
        
        # Test 1.1: Login
        self.run_test(
            "AUTH-001",
            "Donor Login",
            "POST",
            "/auth/donor/login",
            {"phone_number": TEST_DONOR_PHONE, "password": TEST_DONOR_PASSWORD},
            expected_keys=["access_token", "user_id"],
            save_token=True
        )
        
        # Test 1.2: Get Profile
        self.run_test(
            "AUTH-002",
            "Get Donor Profile",
            "GET",
            "/donors/me",
            None,
            expected_keys=["id", "name", "email"],
            requires_auth=True
        )
    
    def test_ngo_operations(self):
        """Test NGO search and retrieval"""
        print(f"\n{Colors.BOLD}[2] NGO OPERATIONS TESTS{Colors.END}")
        print("-" * 80)
        
        # Test 2.1: Search NGOs
        result = self.run_test(
            "NGO-001",
            "Search NGOs",
            "GET",
            "/search/ngos?limit=5",
            None,
            expected_keys=["results"],
            requires_auth=True
        )
        
        # Save first NGO ID for later tests
        if result and result.response_data:
            results = result.response_data.get("results", [])
            if results and len(results) > 0:
                self.test_ngo_id = results[0].get("id")
                print(f"  {Colors.BLUE}→ Using NGO ID: {self.test_ngo_id}{Colors.END}")
        
        # Test 2.2: Get NGO Detail
        if self.test_ngo_id:
            self.run_test(
                "NGO-002",
                "Get NGO Detail",
                "GET",
                f"/ngo/{self.test_ngo_id}",
                None,
                expected_keys=["id", "name"],
                requires_auth=True
            )
    
    def test_donation_creation(self):
        """Test donation creation flow"""
        print(f"\n{Colors.BOLD}[3] DONATION CREATION TESTS{Colors.END}")
        print("-" * 80)
        
        if not self.test_ngo_id:
            print(f"  {Colors.YELLOW}⚠ Skipping donation tests - no NGO ID available{Colors.END}")
            return
        
        # Test 3.1: Create One-Time Donation
        result = self.run_test(
            "DON-001",
            "Create One-Time Donation",
            "POST",
            "/api/donations/one-time",
            {
                "donor_id": self.donor_id,
                "ngo_id": self.test_ngo_id,
                "amount": 101,
                "currency": "INR",
                "payment_method": "upi_vpa",
                "is_anonymous": False
            },
            expected_keys=["session_id", "donation_id", "gateway_order_id"],
            requires_auth=True
        )
        
        # Save donation ID for later tests
        if result and result.response_data:
            self.test_donation_id = result.response_data.get("donation_id")
            print(f"  {Colors.BLUE}→ Created donation ID: {self.test_donation_id}{Colors.END}")
            print(f"  {Colors.BLUE}→ Razorpay order ID: {result.response_data.get('gateway_order_id')}{Colors.END}")
    
    def test_history_retrieval(self):
        """Test donation history"""
        print(f"\n{Colors.BOLD}[4] HISTORY RETRIEVAL TESTS{Colors.END}")
        print("-" * 80)
        
        # Test 4.1: Get Donation History
        result = self.run_test(
            "HIST-001",
            "Get Donation History",
            "GET",
            "/api/donations/history?limit=10",
            None,
            expected_keys=["donations", "total_count"],
            requires_auth=True
        )
        
        if result and result.response_data:
            total = result.response_data.get("total_count", 0)
            donations = result.response_data.get("donations", [])
            print(f"  {Colors.BLUE}→ Total donations: {total}{Colors.END}")
            print(f"  {Colors.BLUE}→ Retrieved: {len(donations)} donations{Colors.END}")
    
    def run_test(
        self, 
        test_id: str, 
        name: str, 
        method: str, 
        endpoint: str, 
        payload: Optional[Dict], 
        expected_keys: Optional[List[str]] = None, 
        requires_auth: bool = False, 
        save_token: bool = False
    ) -> Optional[TestResult]:
        """Execute a single test case"""
        start_time = time.time()
        
        try:
            # Prepare request
            url = f"{BASE_URL}{endpoint}"
            headers = {"Content-Type": "application/json"}
            
            if requires_auth:
                if not self.auth_token:
                    raise Exception("Authentication required but no token available")
                headers["Authorization"] = f"Bearer {self.auth_token}"
            
            # Make request
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=payload, headers=headers, timeout=10)
            elif method == "PUT":
                response = requests.put(url, json=payload, headers=headers, timeout=10)
            elif method == "DELETE":
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            duration = time.time() - start_time
            
            # Validate response
            if response.status_code not in [200, 201]:
                error_detail = response.text
                try:
                    error_json = response.json()
                    error_detail = error_json.get("detail", response.text)
                except:
                    pass
                raise Exception(f"HTTP {response.status_code}: {error_detail}")
            
            data = response.json()
            
            # Validate expected keys
            if expected_keys:
                missing_keys = [key for key in expected_keys if key not in data]
                if missing_keys:
                    raise Exception(f"Missing expected keys: {missing_keys}")
            
            # Save token if needed
            if save_token and "access_token" in data:
                self.auth_token = data["access_token"]
                self.donor_id = data.get("user_id")
                print(f"  {Colors.BLUE}→ Authenticated as donor: {self.donor_id}{Colors.END}")
            
            # Test passed
            result = TestResult(test_id, name, True, duration, response_data=data)
            self.results.append(result)
            print(f"  {Colors.GREEN}[PASS] {test_id}: {name} ({duration:.3f}s){Colors.END}")
            return result
            
        except requests.exceptions.Timeout:
            duration = time.time() - start_time
            error = "Request timeout (>10s)"
            result = TestResult(test_id, name, False, duration, error=error)
            self.results.append(result)
            print(f"  {Colors.RED}[FAIL] {test_id}: {name} - {error}{Colors.END}")
            return result
            
        except requests.exceptions.ConnectionError:
            duration = time.time() - start_time
            error = "Connection error - is backend running?"
            result = TestResult(test_id, name, False, duration, error=error)
            self.results.append(result)
            print(f"  {Colors.RED}[FAIL] {test_id}: {name} - {error}{Colors.END}")
            return result
            
        except Exception as e:
            duration = time.time() - start_time
            result = TestResult(test_id, name, False, duration, error=str(e))
            self.results.append(result)
            print(f"  {Colors.RED}[FAIL] {test_id}: {name} - {e}{Colors.END}")
            return result
    
    def print_summary(self):
        """Print test execution summary"""
        print(f"\n{Colors.BOLD}{'=' * 80}{Colors.END}")
        print(f"{Colors.BOLD}TEST SUMMARY{Colors.END}")
        print(f"{Colors.BOLD}{'=' * 80}{Colors.END}\n")
        
        passed = sum(1 for r in self.results if r.passed)
        failed = sum(1 for r in self.results if not r.passed)
        total = len(self.results)
        
        if total == 0:
            print(f"{Colors.YELLOW}No tests executed{Colors.END}")
            return
        
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        print(f"Total Tests:  {total}")
        print(f"Passed:       {Colors.GREEN}{passed} ({pass_rate:.1f}%){Colors.END}")
        print(f"Failed:       {Colors.RED}{failed} ({(100-pass_rate):.1f}%){Colors.END}")
        
        # Calculate average duration
        avg_duration = sum(r.duration for r in self.results) / total
        print(f"Avg Duration: {avg_duration:.3f}s")
        
        if failed > 0:
            print(f"\n{Colors.BOLD}{Colors.RED}FAILED TESTS:{Colors.END}")
            for result in self.results:
                if not result.passed:
                    print(f"  {Colors.RED}[FAIL] {result.test_id}: {result.name}{Colors.END}")
                    print(f"    Error: {result.error}")
        
        print(f"\n{Colors.BOLD}{'=' * 80}{Colors.END}")
        
        if failed == 0:
            print(f"{Colors.GREEN}{Colors.BOLD}[PASS] ALL TESTS PASSED!{Colors.END}\n")
        else:
            print(f"{Colors.RED}{Colors.BOLD}[FAIL] SOME TESTS FAILED{Colors.END}\n")


def main():
    """Main entry point"""
    print(f"\n{Colors.BOLD}SevaPath E2E Test Suite{Colors.END}")
    print(f"Testing backend API endpoints used by frontend\n")
    
    suite = E2ETestSuite()
    suite.run_all_tests()


if __name__ == "__main__":
    main()
