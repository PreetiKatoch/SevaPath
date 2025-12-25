# Database Dump Guide - NGO Donation Platform

Complete guide for exporting database data in various formats.

## Quick Start

### Dump All Tables to JSON
```bash
python dump_database.py all
```

### Dump All Tables to Single JSON File
```bash
python dump_database.py single -o backup.json
```

### Dump All Tables to SQL
```bash
python dump_database.py sql -o backup.sql
```

### Dump Specific Table
```bash
python dump_database.py table donors
```

---

## Available Commands

### 1. List All Tables
```bash
python dump_database.py list
```

**Output:**
```
Available tables:
  - api_keys
  - audit_logs
  - campaigns
  - donations
  - donors
  - fraud_alerts
  - ngos
  - rating_history
  - receipts
  - webhooks

Total: 10 tables
```

### 2. Dump All Tables (Separate Files)
```bash
python dump_database.py all
```

Creates a `database_dumps/` directory with:
- `donors_20241211_143022.json`
- `ngos_20241211_143022.json`
- `donations_20241211_143022.json`
- ... (one file per table)
- `dump_summary_20241211_143022.json` (summary)

**Custom output directory:**
```bash
python dump_database.py all -o my_backups
```

### 3. Dump All Tables (Single File)
```bash
python dump_database.py single
```

Creates `database_dump.json` with all tables in one file:
```json
{
  "timestamp": "2024-12-11T14:30:22",
  "tables": {
    "donors": [...],
    "ngos": [...],
    "donations": [...]
  }
}
```

**Custom output file:**
```bash
python dump_database.py single -o complete_backup.json
```

### 4. Dump All Tables to SQL
```bash
python dump_database.py sql
```

Creates `database_dump.sql` with INSERT statements:
```sql
-- Database dump generated at 2024-12-11T14:30:22
-- NGO Donation Platform

-- Table: donors
INSERT INTO donors (id, name, email, ...) VALUES ('...', '...', '...');
INSERT INTO donors (id, name, email, ...) VALUES ('...', '...', '...');
-- 10 rows inserted into donors

-- Table: ngos
INSERT INTO ngos (id, name, city, ...) VALUES ('...', '...', '...');
...
```

**Custom output file:**
```bash
python dump_database.py sql -o backup.sql
```

### 5. Dump Specific Table
```bash
python dump_database.py table donors
```

**To CSV:**
```bash
python dump_database.py csv donors
```

**Custom output:**
```bash
python dump_database.py table donors -o exports/donors.json
```

### 6. Dump Multiple Tables
```bash
python dump_database.py tables donors ngos donations
```

**To CSV:**
```bash
python dump_database.py tables donors ngos -f csv
```

---

## Using Python API

### Basic Usage

```python
from src.utils.database_dump import DatabaseDumper

# Create dumper instance
with DatabaseDumper() as dumper:
    # Dump single table to JSON
    data = dumper.dump_table_to_json('donors', 'donors.json')
    print(f"Dumped {len(data)} rows")
    
    # Dump table to CSV
    dumper.dump_table_to_csv('ngos', 'ngos.csv')
    
    # Get all table names
    tables = dumper.get_all_table_names()
    print(f"Found {len(tables)} tables")
```

### Dump All Tables

```python
from src.utils.database_dump import dump_all_tables

# To separate JSON files
results = dump_all_tables(format='json', output='backups')

# To single JSON file
data = dump_all_tables(format='json_single', output='backup.json')

# To SQL file
dump_all_tables(format='sql', output='backup.sql')
```

### Dump Specific Tables

```python
from src.utils.database_dump import dump_specific_tables

# Dump specific tables to JSON
results = dump_specific_tables(
    table_names=['donors', 'ngos', 'donations'],
    format='json',
    output_dir='exports'
)

# Dump to CSV
results = dump_specific_tables(
    table_names=['donors'],
    format='csv',
    output_dir='exports'
)
```

### Custom Processing

```python
from src.utils.database_dump import DatabaseDumper

with DatabaseDumper() as dumper:
    # Get data without saving
    donors = dumper.dump_table_to_json('donors')
    
    # Process data
    for donor in donors:
        print(f"Donor: {donor['name']}, Email: {donor['email_encrypted']}")
    
    # Filter and save
    active_donors = [d for d in donors if d['is_active']]
    
    import json
    with open('active_donors.json', 'w') as f:
        json.dump(active_donors, f, indent=2)
```

---

## Output Formats

### JSON Format

**Structure:**
```json
[
  {
    "id": "uuid-here",
    "name": "John Doe",
    "email_encrypted": "encrypted-data",
    "created_at": "2024-12-11T14:30:22",
    "is_active": true
  },
  ...
]
```

**Advantages:**
- Easy to parse
- Preserves data types
- Human-readable
- Good for backups

### CSV Format

**Structure:**
```csv
id,name,email_encrypted,created_at,is_active
uuid-here,John Doe,encrypted-data,2024-12-11T14:30:22,true
...
```

**Advantages:**
- Excel compatible
- Smaller file size
- Easy to import
- Good for analysis

### SQL Format

**Structure:**
```sql
INSERT INTO donors (id, name, email_encrypted, created_at, is_active) 
VALUES ('uuid-here', 'John Doe', 'encrypted-data', '2024-12-11T14:30:22', 1);
```

**Advantages:**
- Direct database import
- Preserves schema
- Good for migrations
- Database-agnostic

---

## Advanced Usage

### Scheduled Backups (Windows Task Scheduler)

Create `backup_database.bat`:
```batch
@echo off
cd C:\Path\To\Your\Project
call venv\Scripts\activate.bat

REM Create timestamped backup
set timestamp=%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set timestamp=%timestamp: =0%

python dump_database.py single -o backups\backup_%timestamp%.json

echo Backup complete: backup_%timestamp%.json
```

Schedule in Task Scheduler to run daily.

### Backup Script with Rotation

```python
import os
import glob
from datetime import datetime
from src.utils.database_dump import dump_all_tables

def backup_with_rotation(backup_dir='backups', keep_last=7):
    """Create backup and keep only last N backups"""
    
    # Create backup
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(backup_dir, f'backup_{timestamp}.json')
    
    os.makedirs(backup_dir, exist_ok=True)
    dump_all_tables(format='json_single', output=backup_file)
    
    print(f"✓ Backup created: {backup_file}")
    
    # Rotate old backups
    backups = sorted(glob.glob(os.path.join(backup_dir, 'backup_*.json')))
    
    if len(backups) > keep_last:
        for old_backup in backups[:-keep_last]:
            os.remove(old_backup)
            print(f"✓ Removed old backup: {old_backup}")
    
    print(f"✓ Keeping {min(len(backups), keep_last)} most recent backups")

if __name__ == '__main__':
    backup_with_rotation(keep_last=7)
```

### Export for Analysis

```python
from src.utils.database_dump import DatabaseDumper
import pandas as pd

with DatabaseDumper() as dumper:
    # Export to pandas DataFrame
    donors = dumper.dump_table_to_json('donors')
    df = pd.DataFrame(donors)
    
    # Analyze
    print(f"Total donors: {len(df)}")
    print(f"Active donors: {df['is_active'].sum()}")
    
    # Export to Excel
    df.to_excel('donors_analysis.xlsx', index=False)
```

### Selective Export

```python
from src.utils.database_dump import DatabaseDumper

with DatabaseDumper() as dumper:
    # Get all donations
    donations = dumper.dump_table_to_json('donations')
    
    # Filter by date
    from datetime import datetime, timedelta
    last_month = datetime.now() - timedelta(days=30)
    
    recent_donations = [
        d for d in donations 
        if datetime.fromisoformat(d['created_at']) > last_month
    ]
    
    # Save filtered data
    import json
    with open('recent_donations.json', 'w') as f:
        json.dump(recent_donations, f, indent=2)
    
    print(f"Exported {len(recent_donations)} recent donations")
```

---

## Restoring from Backup

### From JSON

```python
import json
from src.database import SessionLocal
from src.models import Donor

# Load backup
with open('donors_backup.json', 'r') as f:
    donors_data = json.load(f)

# Restore to database
db = SessionLocal()
try:
    for donor_data in donors_data:
        donor = Donor(**donor_data)
        db.add(donor)
    
    db.commit()
    print(f"Restored {len(donors_data)} donors")
except Exception as e:
    db.rollback()
    print(f"Error: {e}")
finally:
    db.close()
```

### From SQL

```bash
# For SQLite
sqlite3 ngo_donation.db < backup.sql

# For PostgreSQL
psql -U username -d database_name -f backup.sql
```

---

## Best Practices

### 1. Regular Backups
- Schedule daily backups
- Keep multiple versions
- Store off-site

### 2. Test Restores
- Regularly test backup restoration
- Verify data integrity
- Document restore procedures

### 3. Secure Backups
- Encrypt sensitive data
- Restrict access
- Use secure storage

### 4. Backup Before Changes
- Before migrations
- Before major updates
- Before data cleanup

### 5. Monitor Backup Size
- Track growth trends
- Compress old backups
- Archive historical data

---

## Troubleshooting

### Permission Errors
```bash
# Run with appropriate permissions
python dump_database.py all
```

### Large Tables
```python
# Dump in chunks for very large tables
from src.utils.database_dump import DatabaseDumper

with DatabaseDumper() as dumper:
    # Process in batches
    offset = 0
    batch_size = 1000
    
    while True:
        query = f"SELECT * FROM large_table LIMIT {batch_size} OFFSET {offset}"
        # Process batch...
        offset += batch_size
```

### Memory Issues
```python
# Stream to file instead of loading all in memory
import json

with DatabaseDumper() as dumper:
    with open('output.json', 'w') as f:
        f.write('[')
        
        rows = dumper.dump_table_to_json('large_table')
        for i, row in enumerate(rows):
            if i > 0:
                f.write(',')
            json.dump(row, f)
        
        f.write(']')
```

---

## Examples

### Daily Backup Script
```bash
#!/bin/bash
# daily_backup.sh

DATE=$(date +%Y%m%d)
BACKUP_DIR="backups/$DATE"

mkdir -p $BACKUP_DIR

python dump_database.py all -o $BACKUP_DIR
python dump_database.py sql -o $BACKUP_DIR/backup.sql

echo "Backup complete: $BACKUP_DIR"
```

### Export for Reporting
```python
from src.utils.database_dump import dump_specific_tables

# Export tables needed for reports
tables = ['donations', 'ngos', 'campaigns', 'receipts']
dump_specific_tables(tables, format='csv', output_dir='reports')

print("✓ Report data exported to CSV")
```

### Audit Trail Export
```python
from src.utils.database_dump import DatabaseDumper
from datetime import datetime, timedelta

with DatabaseDumper() as dumper:
    # Export last 30 days of audit logs
    logs = dumper.dump_table_to_json('audit_logs')
    
    cutoff = datetime.now() - timedelta(days=30)
    recent_logs = [
        log for log in logs
        if datetime.fromisoformat(log['timestamp']) > cutoff
    ]
    
    import json
    with open('audit_trail_30days.json', 'w') as f:
        json.dump(recent_logs, f, indent=2)
    
    print(f"Exported {len(recent_logs)} audit log entries")
```

---

## Summary

| Command | Purpose | Output |
|---------|---------|--------|
| `list` | Show all tables | Console |
| `all` | Dump all tables | Multiple JSON files |
| `single` | Dump all tables | Single JSON file |
| `sql` | Dump all tables | SQL file |
| `table <name>` | Dump one table | JSON file |
| `tables <names>` | Dump multiple tables | Multiple files |
| `csv <name>` | Dump to CSV | CSV file |

---

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the examples
3. Check database connectivity
4. Verify table names with `list` command
