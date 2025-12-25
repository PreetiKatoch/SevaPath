"""Verify project setup without installing dependencies"""
import os
import sys

def check_file_exists(filepath):
    """Check if a file exists"""
    exists = os.path.exists(filepath)
    status = "✓" if exists else "✗"
    print(f"{status} {filepath}")
    return exists

def verify_setup():
    """Verify all required files are created"""
    print("Verifying NGO Donation Platform Setup...\n")
    
    required_files = [
        # Configuration files
        "requirements.txt",
        ".env.example",
        ".gitignore",
        "pytest.ini",
        "pyproject.toml",
        ".flake8",
        "alembic.ini",
        "setup.py",
        "Makefile",
        "README.md",
        
        # Source files
        "src/__init__.py",
        "src/config.py",
        "src/database.py",
        "src/redis_client.py",
        "src/main.py",
        
        # Module directories
        "src/models/__init__.py",
        "src/schemas/__init__.py",
        "src/services/__init__.py",
        "src/api/__init__.py",
        "src/utils/__init__.py",
        
        # Test files
        "tests/__init__.py",
        "tests/conftest.py",
        "tests/test_config.py",
        "tests/test_main.py",
        "tests/test_property_example.py",
        
        # Alembic
        "alembic/env.py",
        "alembic/script.py.mako",
    ]
    
    print("Checking required files:")
    all_exist = all(check_file_exists(f) for f in required_files)
    
    print("\n" + "="*50)
    if all_exist:
        print("✓ All required files created successfully!")
        print("\nNext steps:")
        print("1. Create and activate virtual environment:")
        print("   python -m venv venv")
        print("   venv\\Scripts\\activate  (Windows)")
        print("   source venv/bin/activate  (Linux/Mac)")
        print("\n2. Install dependencies:")
        print("   pip install -r requirements.txt")
        print("\n3. Configure environment:")
        print("   cp .env.example .env")
        print("   # Edit .env with your settings")
        print("\n4. Run tests:")
        print("   pytest")
        return 0
    else:
        print("✗ Some files are missing!")
        return 1

if __name__ == "__main__":
    sys.exit(verify_setup())
