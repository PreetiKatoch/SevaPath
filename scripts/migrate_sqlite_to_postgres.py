"""
Migrate Data from SQLite to PostgreSQL

This script migrates all data from SQLite to PostgreSQL while preserving:
- Encrypted fields
- Password hashes
- Timestamps
- Foreign key relationships
- JSON data
- Enum values
"""
import sys
import os
from datetime import datetime
import shutil

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy import create_engine, inspect, text
from src.config import settings


def backup_sqlite_database():
    """Create backup of SQLite database"""
    print("=" * 60)
    print("STEP 1: Backing Up SQLite Database")
    print("=" * 60)
    
    sqlite_db = "ngo_donation.db"
    
    if not os.path.exists(sqlite_db):
        print(f"[WARN] SQLite database not found: {sqlite_db}")
        print("  No data to migrate (fresh installation)")
        return False
    
    # Create backup with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"{sqlite_db}.backup.{timestamp}"
    
    try:
        shutil.copy2(sqlite_db, backup_file)
        file_size = os.path.getsize(backup_file) / 1024  # KB
        print(f"[OK] Backup created: {backup_file}")
        print(f"  Size: {file_size:.2f} KB")
        return True
    except Exception as e:
        print(f"[FAIL] Backup failed: {str(e)}")
        return False


def analyze_sqlite_data():
    """Analyze SQLite database"""
    print("\n" + "=" * 60)
    print("STEP 2: Analyzing SQLite Database")
    print("=" * 60)
    
    try:
        sqlite_engine = create_engine("sqlite:///./ngo_donation.db")
        inspector = inspect(sqlite_engine)
        tables = inspector.get_table_names()
        
        print(f"\nFound {len(tables)} tables:")
        
        total_rows = 0
        table_info = {}
        
        with sqlite_engine.connect() as conn:
            for table in sorted(tables):
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.fetchone()[0]
                total_rows += count
                table_info[table] = count
                if count > 0:
                    print(f"  {table:30} {count:>10,} rows")
        
        print(f"\n[OK] Total rows to migrate: {total_rows:,}")
        return True, table_info
        
    except Exception as e:
        print(f"[FAIL] Analysis failed: {str(e)}")
        return False, {}


def migrate_table_data(sqlite_engine, postgres_engine, table_name):
    """Migrate data for a single table"""
    try:
        # Read from SQLite
        with sqlite_engine.connect() as sqlite_conn:
            result = sqlite_conn.execute(text(f"SELECT * FROM {table_name}"))
            rows = result.fetchall()
            columns = result.keys()
            
            if not rows:
                return 0
            
            # Write to PostgreSQL
            with postgres_engine.connect() as postgres_conn:
                # Build INSERT statement
                cols = ", ".join(columns)
                placeholders = ", ".join([f":{col}" for col in columns])
                insert_sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"
                
                # Insert rows
                for row in rows:
                    row_dict = dict(zip(columns, row))
                    postgres_conn.execute(text(insert_sql), row_dict)
                
                postgres_conn.commit()
            
            return len(rows)
            
    except Exception as e:
        print(f"  [FAIL] {table_name}: {str(e)}")
        raise


def update_sequences(postgres_engine, table_info):
    """Update PostgreSQL sequences after data migration"""
    print("\n" + "=" * 60)
    print("STEP 4: Updating PostgreSQL Sequences")
    print("=" * 60)
    
    try:
        with postgres_engine.connect() as conn:
            # Get all sequences
            result = conn.execute(text("""
                SELECT sequence_name 
                FROM information_schema.sequences 
                WHERE sequence_schema = 'public'
            """))
            sequences = [row[0] for row in result]
            
            for seq in sequences:
                # Extract table name from sequence name (usually tablename_id_seq)
                table_name = seq.replace('_id_seq', '')
                
                if table_name in table_info and table_info[table_name] > 0:
                    # Update sequence to max ID + 1
                    conn.execute(text(f"""
                        SELECT setval('{seq}', 
                            COALESCE((SELECT MAX(id) FROM {table_name}), 1), 
                            true)
                    """))
                    print(f"  [OK] Updated sequence: {seq}")
            
            conn.commit()
            print(f"\n[OK] Updated {len(sequences)} sequences")
            return True
            
    except Exception as e:
        print(f"[FAIL] Sequence update failed: {str(e)}")
        return False


def verify_migration(sqlite_engine, postgres_engine, table_info):
    """Verify row counts match"""
    print("\n" + "=" * 60)
    print("STEP 5: Verifying Migration")
    print("=" * 60)
    
    all_match = True
    
    try:
        with postgres_engine.connect() as conn:
            for table, expected_count in table_info.items():
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                actual_count = result.fetchone()[0]
                
                if actual_count == expected_count:
                    if expected_count > 0:
                        print(f"  [OK] {table:30} {actual_count:>10,} rows")
                else:
                    print(f"  [FAIL] {table:30} Expected: {expected_count}, Got: {actual_count}")
                    all_match = False
        
        if all_match:
            print(f"\n[OK] All row counts match!")
        else:
            print(f"\n[FAIL] Some row counts don't match")
        
        return all_match
        
    except Exception as e:
        print(f"[FAIL] Verification failed: {str(e)}")
        return False


def main():
    """Run migration"""
    print("\n" + "=" * 60)
    print("SQLite to PostgreSQL Data Migration")
    print("=" * 60)
    print()
    
    # Check PostgreSQL URL
    if not settings.database_url.startswith("postgresql://"):
        print("[FAIL] DATABASE_URL is not PostgreSQL")
        print(f"  Current: {settings.database_url}")
        print("\nUpdate .env file with PostgreSQL connection string")
        return False
    
    # Step 1: Backup
    if not backup_sqlite_database():
        print("\n[WARN] No SQLite database to migrate")
        return True  # Not an error, just nothing to do
    
    # Step 2: Analyze
    success, table_info = analyze_sqlite_data()
    if not success:
        return False
    
    # Step 3: Migrate
    print("\n" + "=" * 60)
    print("STEP 3: Migrating Data")
    print("=" * 60)
    
    try:
        sqlite_engine = create_engine("sqlite:///./ngo_donation.db")
        postgres_engine = create_engine(settings.database_url)
        
        # Define migration order (respecting foreign keys)
        migration_order = [
            'donors',
            'ngos',
            'campaigns',
            'donations',
            'recurring_donations',
            'scheduled_donations',
            'receipts',
            'fraud_alerts',
            'rating_history',
            'audit_logs',
            'api_keys',
            'webhooks',
            'webhook_deliveries',
        ]
        
        # Migrate tables in order
        for table in migration_order:
            if table in table_info:
                count = migrate_table_data(sqlite_engine, postgres_engine, table)
                if count > 0:
                    print(f"  [OK] Migrated {table:30} {count:>10,} rows")
        
        # Migrate any remaining tables not in the order list
        for table in table_info:
            if table not in migration_order:
                count = migrate_table_data(sqlite_engine, postgres_engine, table)
                if count > 0:
                    print(f"  [OK] Migrated {table:30} {count:>10,} rows")
        
        print(f"\n[OK] Data migration complete")
        
        # Step 4: Update sequences
        if not update_sequences(postgres_engine, table_info):
            return False
        
        # Step 5: Verify
        if not verify_migration(sqlite_engine, postgres_engine, table_info):
            return False
        
        # Success
        print("\n" + "=" * 60)
        print("[OK] MIGRATION SUCCESSFUL")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run: python scripts/validate_migration.py")
        print("2. Test your application")
        print("3. Verify all features work correctly")
        
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Migration failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nMigration cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
