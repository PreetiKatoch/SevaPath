"""Apply login performance optimizations"""
import subprocess
import sys

def run_command(cmd, description):
    """Run a command and print the result"""
    print(f"\n{description}...")
    print(f"Running: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ Success")
            if result.stdout:
                print(result.stdout)
        else:
            print(f"✗ Failed")
            if result.stderr:
                print(result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print("=" * 60)
    print("Login Performance Optimization")
    print("=" * 60)
    
    # Step 1: Apply database migration for indexes
    print("\n1. Adding database indexes for faster queries")
    success = run_command(
        "alembic upgrade head",
        "Applying database migrations"
    )
    
    if not success:
        print("\n⚠ Warning: Migration failed. You may need to run it manually:")
        print("  alembic upgrade head")
    
    # Step 2: Verify Redis is running
    print("\n2. Checking Redis connection")
    success = run_command(
        "redis-cli ping",
        "Testing Redis connection"
    )
    
    if not success:
        print("\n⚠ Warning: Redis not responding. Make sure Redis is running:")
        print("  Windows: Start Redis service")
        print("  Linux/Mac: redis-server")
    
    # Step 3: Show current configuration
    print("\n3. Current Performance Configuration")
    print("-" * 60)
    print("Password Hashing:")
    print("  - Algorithm: bcrypt")
    print("  - Rounds: 12 (good balance)")
    print("  - Expected time: 0.2-0.5s")
    
    print("\nDatabase:")
    print("  - Pool size: 20")
    print("  - Max overflow: 10")
    print("  - Indexes: phone_number, email (after migration)")
    
    print("\nRedis:")
    print("  - Connection pooling: Enabled")
    print("  - Decode responses: True")
    print("  - Socket keepalive: True")
    
    # Step 4: Recommendations
    print("\n" + "=" * 60)
    print("Next Steps:")
    print("=" * 60)
    print("\n1. Restart your server to apply changes:")
    print("   python -m uvicorn src.main:app --reload")
    
    print("\n2. Test login performance:")
    print("   python test_login_performance.py")
    
    print("\n3. Check server logs for timing details:")
    print("   Look for lines with 'DB query took', 'Password verification took'")
    
    print("\n4. If still slow, see LOGIN_PERFORMANCE_GUIDE.md for more options")
    
    print("\n" + "=" * 60)
    print("Optimization Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()
