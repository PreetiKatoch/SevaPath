#!/usr/bin/env python3
"""
Script to add log_db_operation calls to service files
This adds database operation logging after db.add() and db.commit() calls
"""

import re
from pathlib import Path

# Service files to update
SERVICE_FILES = [
    "src/services/donation_service.py",
    "src/services/ngo_service.py",
    "src/services/receipt_service.py",
    "src/services/auth_service.py",
    "src/services/dasha_calculation_service.py",
    "src/services/remedy_recommendation_service.py"
]

# Patterns to add logging after
DB_PATTERNS = [
    # Pattern 1: db.add(object) followed by db.commit()
    {
        "pattern": r"(        db\.add\((\w+)\)\n)(        db\.commit\(\))",
        "replacement": r"\1        log_db_operation('INSERT', '\2', \2.id if hasattr(\2, 'id') else None)\n\3"
    },
    # Pattern 2: object.status = ... followed by db.commit()
    {
        "pattern": r"(        (\w+)\.status = [^\n]+\n)(        db\.commit\(\))",
        "replacement": r"\1        log_db_operation('UPDATE', '\2', \2.id if hasattr(\2, 'id') else None, {'status': \2.status})\n\3"
    }
]

def add_db_logging(content: str) -> tuple[str, int]:
    """Add database operation logging"""
    changes = 0
    
    # Add logging after db.add() calls for NGO
    pattern = r"(        db\.add\(ngo\)\n)"
    if re.search(pattern, content):
        replacement = r"\1        log_db_operation('INSERT', 'ngos', ngo.id)\n"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += content.count(pattern)
            content = new_content
    
    # Add logging after db.add() calls for donor
    pattern = r"(        db\.add\(donor\)\n)"
    if re.search(pattern, content):
        replacement = r"\1        log_db_operation('INSERT', 'donors', donor.id)\n"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += content.count(pattern)
            content = new_content
    
    # Add logging after db.add() calls for receipt
    pattern = r"(        self\.db\.add\(receipt\)\n        self\.db\.flush\(\))"
    if re.search(pattern, content):
        replacement = r"\1\n        log_db_operation('INSERT', 'receipts', receipt.id)"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += 1
            content = new_content
    
    # Add logging after db.add() calls for scheduled_donation
    pattern = r"(            db\.add\(scheduled_donation\)\n            db\.commit\(\))"
    if re.search(pattern, content):
        replacement = r"            db.add(scheduled_donation)\n            log_db_operation('INSERT', 'scheduled_donations', scheduled_donation.id)\n            db.commit()"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += 1
            content = new_content
    
    # Add logging after db.add() calls for recurring_donation
    pattern = r"(            db\.add\(recurring_donation\)\n            db\.commit\(\))"
    if re.search(pattern, content):
        replacement = r"            db.add(recurring_donation)\n            log_db_operation('INSERT', 'recurring_donations', recurring_donation.id)\n            db.commit()"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += 1
            content = new_content
    
    # Add logging for donation status updates
    pattern = r"(        donation\.status = status\n)"
    if re.search(pattern, content):
        replacement = r"\1        log_db_operation('UPDATE', 'donations', donation.id, {'status': status.value})\n"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += 1
            content = new_content
    
    # Add logging for NGO status updates
    pattern = r"(        ngo\.status = NGOStatus\.(APPROVED|REJECTED|SUSPENDED)\n)"
    if re.search(pattern, content):
        replacement = r"\1        log_db_operation('UPDATE', 'ngos', ngo.id, {'status': ngo.status.value})\n"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += content.count("ngo.status = NGOStatus.")
            content = new_content
    
    # Add logging for donor birth details updates
    pattern = r"(        donor\.date_of_birth = birth_details\.date_of_birth\n)"
    if re.search(pattern, content):
        replacement = r"\1        log_db_operation('UPDATE', 'donors', donor.id, {'birth_details_updated': True})\n"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += 1
            content = new_content
    
    # Add logging for dasha calculation storage
    pattern = r"(        donor\.current_mahadasha = dasha_periods\.mahadasha\.planet\n)"
    if re.search(pattern, content):
        replacement = r"\1        log_db_operation('UPDATE', 'donors', donor.id, {'dasha_calculated': True})\n"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            changes += 1
            content = new_content
    
    return content, changes

def process_file(filepath: str):
    """Process a single service file"""
    path = Path(filepath)
    if not path.exists():
        print(f"✗ File not found: {filepath}")
        return
    
    print(f"\n📝 Processing {path.name}...")
    
    # Read file content
    content = path.read_text(encoding='utf-8')
    
    # Add database logging
    new_content, changes = add_db_logging(content)
    
    if changes > 0:
        # Write back
        path.write_text(new_content, encoding='utf-8')
        print(f"✓ Added {changes} database operation logs to {filepath}")
    else:
        print(f"  No changes needed for {filepath}")

def main():
    print("=" * 80)
    print("Adding Database Operation Logging to Service Files")
    print("=" * 80)
    
    for service_file in SERVICE_FILES:
        process_file(service_file)
    
    print("\n" + "=" * 80)
    print("✓ Database operation logging added!")
    print("=" * 80)

if __name__ == "__main__":
    main()
