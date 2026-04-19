"""
Verification script for Family Members Management backend foundation (Tasks 1-4)

This script verifies that all backend components are properly implemented:
- Database schema and migration (Task 1)
- Data models and schemas (Task 2)
- Service layer (Task 3)
- API endpoints (Task 4)
"""

import sys
import os

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"✓ {description}: {filepath}")
        return True
    else:
        print(f"✗ {description}: {filepath} NOT FOUND")
        return False

def check_database_table():
    """Check if family_members table exists in database"""
    import subprocess
    try:
        result = subprocess.run(
            ['docker', 'exec', 'ngo-postgres', 'psql', '-U', 'postgres', '-d', 'ngo_donation', '-c', '\\dt family_members'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if 'family_members' in result.stdout:
            print("✓ Database table 'family_members' exists")
            return True
        else:
            print("✗ Database table 'family_members' NOT FOUND")
            return False
    except Exception as e:
        print(f"✗ Could not verify database table: {e}")
        return False

def check_model_implementation():
    """Check if FamilyMember model is properly implemented"""
    try:
        from src.models.family_member import FamilyMember, RelationshipType
        
        # Check if model has required attributes
        required_attrs = [
            'id', 'donor_id', 'encrypted_name', 'encrypted_birth_date',
            'encrypted_birth_time', 'encrypted_birth_place', 'relationship_type',
            'birth_latitude', 'birth_longitude', 'deleted_at'
        ]
        
        for attr in required_attrs:
            if not hasattr(FamilyMember, attr):
                print(f"✗ FamilyMember model missing attribute: {attr}")
                return False
        
        # Check if encryption properties exist
        if not hasattr(FamilyMember, 'name') or not isinstance(getattr(FamilyMember, 'name'), property):
            print("✗ FamilyMember model missing 'name' property")
            return False
        
        # Check if helper methods exist
        if not hasattr(FamilyMember, 'can_calculate_dasha'):
            print("✗ FamilyMember model missing 'can_calculate_dasha' method")
            return False
        
        if not hasattr(FamilyMember, 'is_deleted'):
            print("✗ FamilyMember model missing 'is_deleted' method")
            return False
        
        print("✓ FamilyMember model properly implemented with all required fields and methods")
        return True
    except Exception as e:
        print(f"✗ Error checking FamilyMember model: {e}")
        return False

def check_schemas():
    """Check if Pydantic schemas are properly implemented"""
    try:
        from src.schemas.family_member import (
            FamilyMemberCreate, FamilyMemberUpdate, FamilyMemberResponse,
            FamilyMemberListItem, FamilyMemberList, RelationshipType
        )
        
        print("✓ All Pydantic schemas imported successfully")
        return True
    except Exception as e:
        print(f"✗ Error importing schemas: {e}")
        return False

def check_service_layer():
    """Check if FamilyMemberService is properly implemented"""
    try:
        from src.services.family_member_service import FamilyMemberService
        
        # Check if service has required methods
        required_methods = [
            'create_family_member', 'get_family_members', 'get_family_member_by_id',
            'update_family_member', 'delete_family_member'
        ]
        
        for method in required_methods:
            if not hasattr(FamilyMemberService, method):
                print(f"✗ FamilyMemberService missing method: {method}")
                return False
        
        print("✓ FamilyMemberService properly implemented with all CRUD methods")
        return True
    except Exception as e:
        print(f"✗ Error checking FamilyMemberService: {e}")
        return False

def check_api_endpoints():
    """Check if API endpoints are properly implemented"""
    try:
        from src.api.family_members import router
        
        # Check if router has routes
        if not router.routes:
            print("✗ Family members router has no routes")
            return False
        
        # Check for expected endpoints (with prefix)
        route_paths = [route.path for route in router.routes]
        expected_paths = [
            '/api/family-members',
            '/api/family-members/{family_member_id}',
            '/api/family-members/{family_member_id}/remedies'
        ]
        
        missing_paths = []
        for path in expected_paths:
            if not any(path in route_path for route_path in route_paths):
                missing_paths.append(path)
        
        if missing_paths:
            print(f"✗ Missing API endpoints: {missing_paths}")
            return False
        
        print(f"✓ API router properly configured with {len(router.routes)} endpoints")
        return True
    except Exception as e:
        print(f"✗ Error checking API endpoints: {e}")
        return False

def check_api_registration():
    """Check if family_members router is registered in main app"""
    try:
        with open('src/main.py', 'r') as f:
            content = f.read()
            if 'family_members' in content and 'app.include_router(family_members.router)' in content:
                print("✓ Family members router registered in main app")
                return True
            else:
                print("✗ Family members router NOT registered in main app")
                return False
    except Exception as e:
        print(f"✗ Error checking API registration: {e}")
        return False

def check_donor_model_relationship():
    """Check if Donor model has family_members relationship"""
    try:
        from src.models.donor import Donor
        
        if hasattr(Donor, 'family_members'):
            print("✓ Donor model has family_members relationship")
            return True
        else:
            print("✗ Donor model missing family_members relationship")
            return False
    except Exception as e:
        print(f"✗ Error checking Donor model: {e}")
        return False

def main():
    """Run all verification checks"""
    print("=" * 70)
    print("Family Members Management - Backend Foundation Verification")
    print("=" * 70)
    print()
    
    checks = []
    
    # Task 1: Database schema and migration
    print("Task 1: Database Schema and Migration")
    print("-" * 70)
    checks.append(check_file_exists('alembic/versions/018_add_family_members_table.py', 'Migration file'))
    checks.append(check_database_table())
    print()
    
    # Task 2: Backend data models and schemas
    print("Task 2: Backend Data Models and Schemas")
    print("-" * 70)
    checks.append(check_file_exists('src/models/family_member.py', 'FamilyMember model'))
    checks.append(check_file_exists('src/schemas/family_member.py', 'Pydantic schemas'))
    checks.append(check_model_implementation())
    checks.append(check_schemas())
    checks.append(check_donor_model_relationship())
    print()
    
    # Task 3: Family member service layer
    print("Task 3: Family Member Service Layer")
    print("-" * 70)
    checks.append(check_file_exists('src/services/family_member_service.py', 'FamilyMemberService'))
    checks.append(check_service_layer())
    print()
    
    # Task 4: Family members API endpoints
    print("Task 4: Family Members API Endpoints")
    print("-" * 70)
    checks.append(check_file_exists('src/api/family_members.py', 'API endpoints'))
    checks.append(check_api_endpoints())
    checks.append(check_api_registration())
    print()
    
    # Summary
    print("=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    passed = sum(checks)
    total = len(checks)
    print(f"Checks passed: {passed}/{total}")
    
    if passed == total:
        print("\n✓ ALL CHECKS PASSED - Backend foundation is complete!")
        return 0
    else:
        print(f"\n✗ {total - passed} checks failed - Please review the issues above")
        return 1

if __name__ == '__main__':
    sys.exit(main())
