"""
Verification script for Vedic Astrology feature dependencies.

This script checks if all required dependencies for the Vedic Astrology
donation feature are properly installed.
"""

import sys
from typing import Tuple, List


def check_import(module_name: str, package_name: str = None) -> Tuple[bool, str]:
    """
    Check if a module can be imported.
    
    Args:
        module_name: Name of the module to import
        package_name: Name of the package (if different from module)
    
    Returns:
        Tuple of (success, message)
    """
    package_name = package_name or module_name
    try:
        __import__(module_name)
        return True, f"✅ {package_name} is installed"
    except ImportError as e:
        return False, f"❌ {package_name} is NOT installed: {str(e)}"


def check_env_variables() -> Tuple[bool, List[str]]:
    """
    Check if required environment variables are set.
    
    Returns:
        Tuple of (all_present, messages)
    """
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    required_vars = [
        "ENABLE_VEDIC_ASTROLOGY",
        "DASHA_CACHE_DURATION_DAYS",
        "REMEDY_PRICE_UPDATE_HOURS",
        "GEOCODING_SERVICE",
        "GEOCODING_USER_AGENT"
    ]
    
    messages = []
    all_present = True
    
    for var in required_vars:
        value = os.getenv(var)
        if value is not None:
            messages.append(f"✅ {var} = {value}")
        else:
            messages.append(f"❌ {var} is NOT set")
            all_present = False
    
    return all_present, messages


def main():
    """Main verification function."""
    print("=" * 60)
    print("Vedic Astrology Feature - Dependency Verification")
    print("=" * 60)
    print()
    
    # Check core dependencies
    print("Checking Python Libraries:")
    print("-" * 60)
    
    results = []
    
    # Check geopy
    success, msg = check_import("geopy")
    print(msg)
    results.append(success)
    
    # Check vedicastro
    success, msg = check_import("vedicastro")
    print(msg)
    results.append(success)
    
    if not success:
        print()
        print("⚠️  vedicastro installation requires Visual C++ Build Tools")
        print("   See VEDIC_ASTROLOGY_SETUP.md for installation instructions")
    
    print()
    
    # Check environment variables
    print("Checking Environment Variables:")
    print("-" * 60)
    
    env_success, env_messages = check_env_variables()
    for msg in env_messages:
        print(msg)
    results.append(env_success)
    
    print()
    print("=" * 60)
    
    # Summary
    if all(results):
        print("✅ All dependencies are properly configured!")
        print("   You can proceed with implementing the Vedic Astrology feature.")
        return 0
    else:
        print("⚠️  Some dependencies are missing or not configured.")
        print("   Please review the messages above and:")
        print("   1. Install missing Python packages")
        print("   2. Set missing environment variables in .env")
        print()
        print("   See VEDIC_ASTROLOGY_SETUP.md for detailed instructions.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
