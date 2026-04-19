#!/usr/bin/env python3
"""
Script to add trace logging to API endpoint files
This adds @trace_execution decorators to endpoint functions
"""

import re
from pathlib import Path

# API files to update
API_FILES = [
    "src/api/auth.py",
    "src/api/donation.py",
    "src/api/donor.py",
    "src/api/ngo.py",
    "src/api/payment.py",
    "src/api/receipt.py",
    "src/api/search.py",
    "src/api/vedic_astrology.py",
    "src/api/campaign.py",
    "src/api/analytics.py"
]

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
        new_import = "from src.utils.trace_logging import trace_execution, log_api_request\n"
        content = content[:insert_pos] + new_import + content[insert_pos:]
    
    return content

def add_trace_to_endpoints(content: str) -> tuple[str, int]:
    """Add @trace_execution decorator to API endpoint functions"""
    changes = 0
    
    # Pattern to match FastAPI endpoint decorators followed by function definition
    # Matches: @router.get(...) or @router.post(...) etc.
    pattern = r"(@router\.(get|post|put|delete|patch)\([^\)]+\)\n)(async def |def )(\w+)\("
    
    def replacement(match):
        nonlocal changes
        decorator = match.group(1)
        async_keyword = match.group(3)
        func_name = match.group(4)
        
        # Check if @trace_execution is already there
        # Look backwards from the match to see if there's already a @trace_execution
        start_pos = match.start()
        preceding_text = content[max(0, start_pos-100):start_pos]
        if "@trace_execution" in preceding_text:
            return match.group(0)  # Already has decorator
        
        changes += 1
        return f"{decorator}@trace_execution\n{async_keyword}{func_name}("
    
    new_content = re.sub(pattern, replacement, content)
    return new_content, changes

def process_file(filepath: str):
    """Process a single API file"""
    path = Path(filepath)
    if not path.exists():
        print(f"✗ File not found: {filepath}")
        return
    
    print(f"\n📝 Processing {path.name}...")
    
    # Read file content
    content = path.read_text(encoding='utf-8')
    
    # Add import if missing
    content = add_import_if_missing(content)
    
    # Add decorators to endpoints
    new_content, changes = add_trace_to_endpoints(content)
    
    if changes > 0:
        # Write back
        path.write_text(new_content, encoding='utf-8')
        print(f"✓ Added @trace_execution to {changes} endpoints in {filepath}")
    else:
        print(f"  No changes needed for {filepath}")

def main():
    print("=" * 80)
    print("Adding Trace Logging to API Endpoint Files")
    print("=" * 80)
    
    for api_file in API_FILES:
        process_file(api_file)
    
    print("\n" + "=" * 80)
    print("✓ Trace logging added to all API endpoint files!")
    print("=" * 80)
    print("\nNote: API endpoints will now log:")
    print("  - Function entry/exit with timing")
    print("  - Request parameters (sanitized)")
    print("  - Response data (sanitized)")

if __name__ == "__main__":
    main()
