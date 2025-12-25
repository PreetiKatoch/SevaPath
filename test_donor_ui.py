"""
Test script to verify donor-facing UI implementation
"""
import os
import sys

def test_static_files():
    """Test that all static files exist"""
    print("Testing static files...")
    
    static_files = [
        "src/static/css/main.css",
        "src/static/js/api.js",
        "src/static/js/app.js"
    ]
    
    for file_path in static_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path} exists")
        else:
            print(f"✗ {file_path} missing")
            return False
    
    return True


def test_template_files():
    """Test that all template files exist"""
    print("\nTesting template files...")
    
    template_files = [
        "src/templates/index.html",
        "src/templates/register.html",
        "src/templates/login.html",
        "src/templates/search.html",
        "src/templates/dashboard.html",
        "src/templates/donate.html",
        "src/templates/recurring.html",
        "src/templates/receipts.html",
        "src/templates/privacy.html"
    ]
    
    for file_path in template_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path} exists")
        else:
            print(f"✗ {file_path} missing")
            return False
    
    return True


def test_main_py_updated():
    """Test that main.py has been updated with routes"""
    print("\nTesting main.py updates...")
    
    with open("src/main.py", "r") as f:
        content = f.read()
    
    required_imports = [
        "from fastapi.staticfiles import StaticFiles",
        "from fastapi.responses import FileResponse"
    ]
    
    required_routes = [
        "serve_home",
        "serve_register",
        "serve_login",
        "serve_search",
        "serve_dashboard",
        "serve_donate",
        "serve_recurring",
        "serve_receipts",
        "serve_privacy"
    ]
    
    for import_stmt in required_imports:
        if import_stmt in content:
            print(f"✓ Import found: {import_stmt}")
        else:
            print(f"✗ Import missing: {import_stmt}")
            return False
    
    for route in required_routes:
        if route in content:
            print(f"✓ Route found: {route}")
        else:
            print(f"✗ Route missing: {route}")
            return False
    
    return True


def main():
    """Run all tests"""
    print("=" * 60)
    print("Donor-Facing UI Implementation Test")
    print("=" * 60)
    
    tests = [
        ("Static Files", test_static_files),
        ("Template Files", test_template_files),
        ("Main.py Updates", test_main_py_updated)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ Error in {test_name}: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    all_passed = True
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✓ All tests passed! Donor-facing UI is ready.")
        print("\nTo test the UI:")
        print("1. Start the server: python -m src.main")
        print("2. Open browser to: http://localhost:8000")
        print("3. Navigate through the pages:")
        print("   - Home: http://localhost:8000/")
        print("   - Register: http://localhost:8000/register")
        print("   - Login: http://localhost:8000/login")
        print("   - Search: http://localhost:8000/search")
        print("   - Dashboard: http://localhost:8000/dashboard")
        return 0
    else:
        print("\n✗ Some tests failed. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
