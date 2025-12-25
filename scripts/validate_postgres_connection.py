"""
Validate PostgreSQL Connection and Setup

This script validates that PostgreSQL is properly installed,
configured, and accessible before migration.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy import create_engine, text, inspect
from src.config import settings
import psycopg2
from psycopg2 import sql


def validate_postgres_installed():
    """Check if PostgreSQL is installed and accessible"""
    print("=" * 60)
    print("STEP 1: Validating PostgreSQL Installation")
    print("=" * 60)
    
    try:
        # Try to import psycopg2
        import psycopg2
        print("[OK] psycopg2 library installed")
        return True
    except ImportError:
        print("[FAIL] psycopg2 not installed")
        print("\nInstall with: pip install psycopg2-binary")
        return False


def validate_database_url():
    """Validate DATABASE_URL format"""
    print("\n" + "=" * 60)
    print("STEP 2: Validating Database URL")
    print("=" * 60)
    
    db_url = settings.database_url
    print(f"Database URL: {db_url}")
    
    if not db_url.startswith("postgresql://"):
        print("[FAIL] DATABASE_URL must start with 'postgresql://'")
        print(f"  Current: {db_url}")
        print("\nUpdate .env file with:")
        print("DATABASE_URL=postgresql://user:password@localhost:5432/ngo_donation_platform")
        return False
    
    print("[OK] Database URL format is correct")
    return True


def test_connection():
    """Test connection to PostgreSQL"""
    print("\n" + "=" * 60)
    print("STEP 3: Testing PostgreSQL Connection")
    print("=" * 60)
    
    try:
        engine = create_engine(settings.database_url)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"[OK] Connected to PostgreSQL")
            print(f"  Version: {version.split(',')[0]}")
            return True, engine
    except Exception as e:
        print(f"[FAIL] Connection failed: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Ensure PostgreSQL service is running")
        print("2. Verify username/password in .env")
        print("3. Check if database exists")
        print("4. Verify port 5432 is accessible")
        return False, None


def check_database_exists(engine):
    """Check if database exists and is accessible"""
    print("\n" + "=" * 60)
    print("STEP 4: Checking Database")
    print("=" * 60)
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT current_database()"))
            db_name = result.fetchone()[0]
            print(f"[OK] Connected to database: {db_name}")
            
            # Check if we can create tables
            result = conn.execute(text(
                "SELECT has_schema_privilege('public', 'CREATE')"
            ))
            can_create = result.fetchone()[0]
            
            if can_create:
                print("[OK] User has CREATE privileges")
            else:
                print("[FAIL] User lacks CREATE privileges")
                print("\nRun in psql:")
                print(f"GRANT ALL ON SCHEMA public TO {settings.database_url.split('@')[0].split(':')[1].split('//')[-1]};")
                return False
            
            return True
    except Exception as e:
        print(f"[FAIL] Database check failed: {str(e)}")
        return False


def check_existing_tables(engine):
    """Check if tables already exist"""
    print("\n" + "=" * 60)
    print("STEP 5: Checking Existing Tables")
    print("=" * 60)
    
    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        if tables:
            print(f"[WARN] Found {len(tables)} existing tables:")
            for table in tables[:10]:  # Show first 10
                print(f"  - {table}")
            if len(tables) > 10:
                print(f"  ... and {len(tables) - 10} more")
            
            print("\nOptions:")
            print("1. Drop all tables and start fresh (data will be lost)")
            print("2. Keep existing tables (migration may fail if schema differs)")
            print("3. Cancel and backup existing data first")
            
            return False  # Require user decision
        else:
            print("[OK] No existing tables found (clean database)")
            return True
    except Exception as e:
        print(f"[FAIL] Table check failed: {str(e)}")
        return False


def test_basic_operations(engine):
    """Test basic database operations"""
    print("\n" + "=" * 60)
    print("STEP 6: Testing Basic Operations")
    print("=" * 60)
    
    try:
        with engine.connect() as conn:
            # Create test table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS _migration_test (
                    id SERIAL PRIMARY KEY,
                    test_data VARCHAR(100)
                )
            """))
            conn.commit()
            print("[OK] CREATE TABLE successful")
            
            # Insert test data
            conn.execute(text("""
                INSERT INTO _migration_test (test_data) 
                VALUES ('test')
            """))
            conn.commit()
            print("[OK] INSERT successful")
            
            # Select test data
            result = conn.execute(text("""
                SELECT test_data FROM _migration_test
            """))
            data = result.fetchone()[0]
            print(f"[OK] SELECT successful (retrieved: '{data}')")
            
            # Drop test table
            conn.execute(text("DROP TABLE _migration_test"))
            conn.commit()
            print("[OK] DROP TABLE successful")
            
            return True
    except Exception as e:
        print(f"[FAIL] Basic operations failed: {str(e)}")
        return False


def check_performance_settings(engine):
    """Check PostgreSQL performance settings"""
    print("\n" + "=" * 60)
    print("STEP 7: Checking Performance Settings")
    print("=" * 60)
    
    try:
        with engine.connect() as conn:
            # Check max connections
            result = conn.execute(text("SHOW max_connections"))
            max_conn = result.fetchone()[0]
            print(f"  Max connections: {max_conn}")
            
            # Check shared buffers
            result = conn.execute(text("SHOW shared_buffers"))
            shared_buf = result.fetchone()[0]
            print(f"  Shared buffers: {shared_buf}")
            
            # Check work mem
            result = conn.execute(text("SHOW work_mem"))
            work_mem = result.fetchone()[0]
            print(f"  Work memory: {work_mem}")
            
            print("\n[OK] Performance settings retrieved")
            print("  (These can be tuned later for better performance)")
            
            return True
    except Exception as e:
        print(f"[WARN] Could not check performance settings: {str(e)}")
        return True  # Non-critical


def main():
    """Run all validation checks"""
    print("\n" + "=" * 60)
    print("PostgreSQL Connection Validation")
    print("=" * 60)
    print()
    
    checks = []
    
    # Run validation checks
    checks.append(("PostgreSQL Installed", validate_postgres_installed()))
    
    if not checks[-1][1]:
        print_summary(checks)
        return False
    
    checks.append(("Database URL Format", validate_database_url()))
    
    if not checks[-1][1]:
        print_summary(checks)
        return False
    
    success, engine = test_connection()
    checks.append(("PostgreSQL Connection", success))
    
    if not success:
        print_summary(checks)
        return False
    
    checks.append(("Database Access", check_database_exists(engine)))
    checks.append(("Existing Tables Check", check_existing_tables(engine)))
    checks.append(("Basic Operations", test_basic_operations(engine)))
    checks.append(("Performance Settings", check_performance_settings(engine)))
    
    # Print summary
    print_summary(checks)
    
    # Overall result
    all_passed = all(result for _, result in checks)
    
    if all_passed:
        print("\n" + "=" * 60)
        print("[OK] ALL CHECKS PASSED")
        print("=" * 60)
        print("\nPostgreSQL is ready for migration!")
        print("\nNext steps:")
        print("1. Backup your SQLite database")
        print("2. Run: alembic upgrade head")
        print("3. Run: python scripts/migrate_sqlite_to_postgres.py")
        return True
    else:
        print("\n" + "=" * 60)
        print("[FAIL] SOME CHECKS FAILED")
        print("=" * 60)
        print("\nPlease fix the issues above before proceeding.")
        return False


def print_summary(checks):
    """Print summary of all checks"""
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    for check_name, result in checks:
        status = "[OK] PASS" if result else "[FAIL] FAIL"
        print(f"{status:12} | {check_name}")


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nValidation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
