"""Test login performance and identify bottlenecks"""
import requests
import time
import json

BASE_URL = "http://localhost:8000"

def test_login_performance():
    """Test NGO login performance"""
    
    print("Login Performance Test")
    print("=" * 60)
    
    phone_number = input("Enter NGO phone number: ")
    password = input("Enter password: ")
    
    # Warm-up request
    print("\nWarming up...")
    try:
        requests.post(
            f"{BASE_URL}/auth/ngo/login",
            json={"phone_number": phone_number, "password": password}
        )
    except:
        pass
    
    # Run multiple tests
    num_tests = 5
    times = []
    
    print(f"\nRunning {num_tests} login tests...")
    print("-" * 60)
    
    for i in range(num_tests):
        start = time.time()
        
        try:
            response = requests.post(
                f"{BASE_URL}/auth/ngo/login",
                json={"phone_number": phone_number, "password": password},
                headers={"Content-Type": "application/json"}
            )
            
            elapsed = time.time() - start
            times.append(elapsed)
            
            status = "✓" if response.status_code == 200 else "✗"
            print(f"Test {i+1}: {status} {elapsed:.3f}s (Status: {response.status_code})")
            
        except Exception as e:
            elapsed = time.time() - start
            print(f"Test {i+1}: ✗ {elapsed:.3f}s (Error: {e})")
    
    if times:
        print("\n" + "=" * 60)
        print("Performance Summary:")
        print(f"  Average: {sum(times)/len(times):.3f}s")
        print(f"  Min:     {min(times):.3f}s")
        print(f"  Max:     {max(times):.3f}s")
        print("=" * 60)
        
        avg_time = sum(times)/len(times)
        
        print("\nPerformance Analysis:")
        if avg_time < 0.5:
            print("  ✓ Excellent - Login is fast")
        elif avg_time < 1.0:
            print("  ✓ Good - Login is acceptable")
        elif avg_time < 2.0:
            print("  ⚠ Moderate - Login is a bit slow")
        else:
            print("  ✗ Slow - Login needs optimization")
        
        print("\nCommon causes of slow login:")
        print("  1. Password hashing (bcrypt) - Expected ~0.2-0.5s")
        print("  2. Database queries - Should be <0.1s")
        print("  3. Redis operations - Should be <0.05s")
        print("  4. Network latency - Varies")
        
        print("\nCheck server logs for detailed timing breakdown")
        print("Look for lines with 'DB query took', 'Password verification took', etc.")

if __name__ == "__main__":
    test_login_performance()
