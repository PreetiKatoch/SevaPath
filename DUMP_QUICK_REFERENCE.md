# Database Dump - Quick Reference Card

## 🚀 Most Common Commands

```bash
# List all tables
python dump_database.py list

# Backup everything (separate files)
python dump_database.py all

# Backup everything (single file)
python dump_database.py single -o backup.json

# Backup to SQL
python dump_database.py sql -o backup.sql

# Export specific table
python dump_database.py table donors

# Export to CSV
python dump_database.py csv donors -o donors.csv

# Export multiple tables
python dump_database.py tables donors ngos donations
```

## 📦 Python API

```python
from src.utils.database_dump import DatabaseDumper, dump_all_tables

# Quick dump all tables
dump_all_tables(format='json_single', output='backup.json')

# Dump specific table
with DatabaseDumper() as dumper:
    data = dumper.dump_table_to_json('donors', 'donors.json')
    print(f"Exported {len(data)} rows")
```

## 📊 Available Tables

- `donors` - Donor accounts and profiles
- `ngos` - NGO organizations
- `donations` - Donation transactions
- `campaigns` - Fundraising campaigns
- `receipts` - Tax receipts
- `audit_logs` - Audit trail
- `fraud_alerts` - Fraud detection alerts
- `rating_history` - NGO rating changes
- `api_keys` - API access keys
- `webhooks` - Webhook configurations

## 💡 Common Use Cases

### Daily Backup
```bash
python dump_database.py single -o backups/daily_$(date +%Y%m%d).json
```

### Export for Analysis
```bash
python dump_database.py csv donations -o analysis/donations.csv
python dump_database.py csv ngos -o analysis/ngos.csv
```

### Before Migration
```bash
python dump_database.py sql -o pre_migration_backup.sql
```

### Audit Export
```bash
python dump_database.py table audit_logs -o audit_$(date +%Y%m).json
```

## 🔧 Troubleshooting

**Can't find tables?**
```bash
python dump_database.py list
```

**Permission error?**
- Check database file permissions
- Ensure virtual environment is activated

**Large file?**
- Use separate files: `python dump_database.py all`
- Or export specific tables only

## 📖 Full Documentation

See [DATABASE_DUMP_GUIDE.md](DATABASE_DUMP_GUIDE.md) for complete documentation.
