#!/usr/bin/env python3
"""
Script to add trace logging to all service files
This adds @trace_execution decorators and log_db_operation calls
"""

import re
from pathlib import Path

# Service files to update
SERVICE_FILES = [
    "src/services/donation_service.py",
    "src/services/ngo_service.py",
    "src/services/receipt_service.py",
    "src/services/search_service.py",
    "src/services/auth_service.py",
    "src/services/dasha_calculation_service.py",
    "src/services/vedic_astrology_service.py",
    "src/services/remedy_recommendation_service.py"
]

# Methods to add @trace_execution decorator to
# Format: {filename: [method_names]}
METHODS_TO_TRACE = {
    "donation_service.py": [
        "create_one_time_donation",
        "create_scheduled_donation",
        "setup_recurring_donation",
        "update_recurring_donation",
        "cancel_recurring_donation",
        "get_donation_history",
        "update_donation_status",
        "process_due_scheduled_donations",
        "process_due_recurring_payments"
    ],
    "ngo_service.py": [
        "register_ngo",
        "get_ngo_by_id",
        "update_ngo_profile",
        "verify_ngo",
        "suspend_ngo",
        "register_payment_identifier"
    ],
    "receipt_service.py": [
        "generate_receipt",
        "get_receipt",
        "get_receipts",
        "deliver_receipt",
        "bulk_download"
    ],
    "search_service.py": [
        "search_ngos",
        "get_autocomplete_suggestions"
    ],
    "auth_service.py": [
        "authenticate_donor",
        "authenticate_ngo",
        "create_tokens_and_session",
        "refresh_access_token",
        "logout",
        "reset_password"
    ],
    "dasha_calculation_service.py": [
        "update_donor_birth_details",
        "calculate_and_store_dasha",
        "get_donor_dasha"
    ],
    "vedic_astrology_service.py": [
        "calculate_dasha_periods",
        "validate_birth_details",
        "get_all_dasha_periods"
    ],
    "remedy_recommendation_service.py": [
        "calculate_equivalent_amount",
        "find_matching_ngos",
        "generate_recommendations",
        "expire_old_recommendations"
    ]
}

def add_import_if_missing(content: str) -> str:
    """Add trace logging import if not present"""
    if "from src.utils.trace_logging import" in content:
        return content
    
    # Find the last import statement
    import_pattern = r"(from src\.[^\n]+\nimport [^\n]+\n)"
    matches = list(re.finditer(import_pattern, content))
    
    if matches:
        last_import = matches[-1]
        insert_pos = last_import.end()
        new_import = "from src.utils.trace_logging import trace_execution, log_db_operation\n"
        content = content[:insert_pos] + new_import + content[insert_pos:]
    
    return content

def add_trace_decorator(content: str, method_name: str) -> str:
    """Add @trace_execution decorator to a method"""
    # Pattern to match method definition
    # Handles both @staticmethod and regular methods
    patterns = [
        # For @staticmethod methods
        rf"(    @staticmethod\n)(    def {method_name}\()",
        # For regular methods
        rf"(    )(def {method_name}\()"
    ]
    
    for pattern in patterns:
        if re.search(pattern, content):
            # Check if @trace_execution is already there
            check_pattern = rf"@trace_execution\s+def {method_name}\("
            if re.search(check_pattern, content):
                print(f"  ✓ {method_name} already has @trace_execution")
                return content
            
            # Add the decorator
            replacement = r"\1    @trace_execution\n\2"
            content = re.sub(pattern, replacement, content)
            print(f"  + Added @trace_execution to {method_name}")
            return content
    
    print(f"  ✗ Could not find method {method_name}")
    return content

def process_file(filepath: str):
    """Process a single service file"""
    path = Path(filepath)
    if not path.exists():
        print(f"✗ File not found: {filepath}")
        return
    
    print(f"\n📝 Processing {path.name}...")
    
    # Read file content
    content = path.read_text(encoding='utf-8')
    
    # Add import if missing
    content = add_import_if_missing(content)
    
    # Get methods to trace for this file
    filename = path.name
    methods = METHODS_TO_TRACE.get(filename, [])
    
    # Add decorators to methods
    for method in methods:
        content = add_trace_decorator(content, method)
    
    # Write back
    path.write_text(content, encoding='utf-8')
    print(f"✓ Updated {filepath}")

def main():
    print("=" * 80)
    print("Adding Trace Logging to Service Files")
    print("=" * 80)
    
    for service_file in SERVICE_FILES:
        process_file(service_file)
    
    print("\n" + "=" * 80)
    print("✓ Trace logging added to all service files!")
    print("=" * 80)

if __name__ == "__main__":
    main()
