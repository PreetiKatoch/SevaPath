"""
Test script to verify birth details form component
"""
import os
import sys

def test_files_exist():
    """Test that all required files exist"""
    files = [
        'src/templates/birth-details.html',
        'src/static/js/birth-details.js',
    ]
    
    print("Checking if files exist...")
    for file in files:
        if os.path.exists(file):
            print(f"✓ {file} exists")
        else:
            print(f"✗ {file} missing")
            return False
    
    return True


def test_html_structure():
    """Test that HTML has required elements"""
    print("\nChecking HTML structure...")
    
    with open('src/templates/birth-details.html', 'r', encoding='utf-8') as f:
        html = f.read()
    
    required_elements = [
        'id="date-of-birth"',
        'type="date"',
        'id="time-of-birth"',
        'type="time"',
        'id="place-of-birth"',
        'type="text"',
        'id="birth-details-form"',
        'datalist id="place-suggestions"',
    ]
    
    for element in required_elements:
        if element in html:
            print(f"✓ Found {element}")
        else:
            print(f"✗ Missing {element}")
            return False
    
    return True


def test_javascript_functions():
    """Test that JavaScript has required functions"""
    print("\nChecking JavaScript functions...")
    
    with open('src/static/js/birth-details.js', 'r', encoding='utf-8') as f:
        js = f.read()
    
    required_functions = [
        'loadExistingBirthDetails',
        'formatTime',
        'addEventListener',
        'place-of-birth',
        'place-suggestions',
    ]
    
    for func in required_functions:
        if func in js:
            print(f"✓ Found {func}")
        else:
            print(f"✗ Missing {func}")
            return False
    
    return True


def test_api_methods():
    """Test that API methods are added"""
    print("\nChecking API methods...")
    
    with open('src/static/js/api.js', 'r', encoding='utf-8') as f:
        api_js = f.read()
    
    required_methods = [
        'updateBirthDetails',
        'getBirthDetails',
        'getDasha',
        'getRecommendations',
    ]
    
    for method in required_methods:
        if method in api_js:
            print(f"✓ Found {method}")
        else:
            print(f"✗ Missing {method}")
            return False
    
    return True


def test_route_added():
    """Test that route is added to main.py"""
    print("\nChecking route in main.py...")
    
    with open('src/main.py', 'r', encoding='utf-8') as f:
        main_py = f.read()
    
    if '/birth-details' in main_py and 'serve_birth_details' in main_py:
        print("✓ Route /birth-details added")
        return True
    else:
        print("✗ Route /birth-details not found")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Testing Birth Details Form Component")
    print("=" * 60)
    
    tests = [
        test_files_exist,
        test_html_structure,
        test_javascript_functions,
        test_api_methods,
        test_route_added,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test failed with error: {e}")
            results.append(False)
    
    print("\n" + "=" * 60)
    if all(results):
        print("✓ All tests passed!")
        print("=" * 60)
        return 0
    else:
        print("✗ Some tests failed")
        print("=" * 60)
        return 1


if __name__ == '__main__':
    sys.exit(main())
