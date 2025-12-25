# NGO Status Management Guide

## Overview

The `manage_ngo_status.py` script allows you to change NGO status for testing purposes. This is useful for:
- Approving NGOs so they appear in search results
- Testing different status workflows
- Managing NGO lifecycle states

## NGO Status Types

| Status | Description | Visible in Search? | Can Receive Donations? |
|--------|-------------|-------------------|----------------------|
| **PENDING** | Waiting for approval | ❌ No | ❌ No |
| **APPROVED** | Approved and active | ✅ Yes | ✅ Yes |
| **REJECTED** | Application rejected | ❌ No | ❌ No |
| **SUSPENDED** | Temporarily suspended | ❌ No | ❌ No |

## Quick Commands

### List All NGOs
```bash
python manage_ngo_status.py --list
```
Shows all NGOs grouped by status with their details.

### Approve an NGO
```bash
# By name
python manage_ngo_status.py --approve "Save the Children"

# By phone
python manage_ngo_status.py --approve +919876543210

# By ID
python manage_ngo_status.py --approve abc123-def456-ghi789
```

### Reject an NGO
```bash
python manage_ngo_status.py --reject "NGO Name"
```

### Suspend an NGO
```bash
python manage_ngo_status.py --suspend "NGO Name"
```

### Set Back to Pending
```bash
python manage_ngo_status.py --pending "NGO Name"
```

### Approve All Pending NGOs
```bash
python manage_ngo_status.py --approve-all
```
Useful for quickly approving all NGOs for testing.

### Show NGO Details
```bash
python manage_ngo_status.py --details "NGO Name"
```
Shows complete information about an NGO.

### Set Custom Status
```bash
python manage_ngo_status.py --status "NGO Name" APPROVED
python manage_ngo_status.py --status "NGO Name" REJECTED
python manage_ngo_status.py --status "NGO Name" SUSPENDED
python manage_ngo_status.py --status "NGO Name" PENDING
```

## Common Workflows

### Testing Search Functionality

1. **Create test NGOs** via registration:
   ```
   http://localhost:8000/ngo-portal/register.html
   ```

2. **List all NGOs** to see their status:
   ```bash
   python manage_ngo_status.py --list
   ```

3. **Approve NGOs** so they appear in search:
   ```bash
   python manage_ngo_status.py --approve-all
   ```

4. **Test search**:
   ```
   http://localhost:8000/search.html
   ```

### Testing Status Transitions

1. **Create NGO** (starts as PENDING)
2. **Approve it**:
   ```bash
   python manage_ngo_status.py --approve "NGO Name"
   ```
3. **Verify it appears in search**
4. **Suspend it**:
   ```bash
   python manage_ngo_status.py --suspend "NGO Name"
   ```
5. **Verify it disappears from search**
6. **Re-approve it**:
   ```bash
   python manage_ngo_status.py --approve "NGO Name"
   ```

### Bulk Operations

**Approve all pending NGOs at once:**
```bash
python manage_ngo_status.py --approve-all
```

This is useful when you've created multiple test NGOs and want to make them all searchable quickly.

## Identifier Types

You can identify an NGO using any of these:

1. **NGO ID** (exact match):
   ```bash
   python manage_ngo_status.py --approve "abc123-def456-ghi789"
   ```

2. **NGO Name** (partial match, case-insensitive):
   ```bash
   python manage_ngo_status.py --approve "Save"
   python manage_ngo_status.py --approve "save the children"
   ```

3. **Phone Number** (exact match):
   ```bash
   python manage_ngo_status.py --approve "+919876543210"
   ```

## Output Examples

### List Command
```
====================================================================================================
All NGOs (5):
====================================================================================================

APPROVED (3):
----------------------------------------------------------------------------------------------------
  Save the Children India
    ID: abc123-def456-ghi789
    Phone: +919876543210
    Location: Mumbai, Maharashtra
    Rating: 4.5/5.0
    Causes: Education, Child Welfare

  Green Earth Foundation
    ID: def456-ghi789-jkl012
    Phone: +919876543211
    Location: Bangalore, Karnataka
    Rating: 4.2/5.0
    Causes: Environment, Climate Change

PENDING (2):
----------------------------------------------------------------------------------------------------
  New NGO Waiting Approval
    ID: ghi789-jkl012-mno345
    Phone: +919876543212
    Location: Delhi, Delhi
    Rating: 0.0/5.0
    Causes: Healthcare
```

### Approve Command
```
Searching for NGO: Save the Children

✓ Found NGO: Save the Children India
  ID: abc123-def456-ghi789
  Current Status: PENDING
  New Status: APPROVED
  Verified At: 2025-12-11

✅ Status updated successfully!

What this means:
  ✓ NGO will appear in search results
  ✓ Donors can donate to this NGO
  ✓ NGO can login and manage campaigns
```

## Integration with Search

Only **APPROVED** NGOs appear in search results. The search service filters by status:

```python
# In search_service.py
base_query = db.query(NGO).filter(NGO.status == NGOStatus.APPROVED)
```

So to test search functionality:
1. Create NGOs via registration
2. Approve them using this script
3. They will now appear in search

## Troubleshooting

### "NGO not found"
- Check the NGO name spelling
- Try using phone number instead
- Use `--list` to see all NGOs
- Name matching is case-insensitive and partial

### "No NGOs found in database"
- Create NGOs via: `http://localhost:8000/ngo-portal/register.html`
- Or check if database is properly initialized

### NGO not appearing in search after approval
- Verify status is APPROVED: `python manage_ngo_status.py --details "NGO Name"`
- Clear browser cache
- Check browser console for errors
- Verify search API: `curl http://localhost:8000/search/ngos`

## Database Direct Access

If you need to check status directly in database:

```bash
# Using Python
python -c "from src.database import SessionLocal; from src.models.ngo import NGO; db = SessionLocal(); ngos = db.query(NGO).all(); [print(f'{ngo.name}: {ngo.status.value}') for ngo in ngos]; db.close()"
```

## Best Practices

1. **For Testing**: Use `--approve-all` to quickly make all NGOs searchable
2. **For Demo**: Keep some NGOs in different statuses to show workflow
3. **For Development**: Approve NGOs as needed for feature testing
4. **For Production**: Never use this script - implement proper approval workflow

## Related Files

- `src/models/ngo.py` - NGO model with status enum
- `src/services/search_service.py` - Search service that filters by status
- `src/api/ngo.py` - NGO API endpoints
- `src/templates/ngo/register.html` - NGO registration form

## Quick Reference Card

```bash
# List all NGOs
python manage_ngo_status.py --list

# Approve NGO
python manage_ngo_status.py --approve "NGO Name"

# Approve all
python manage_ngo_status.py --approve-all

# Reject NGO
python manage_ngo_status.py --reject "NGO Name"

# Suspend NGO
python manage_ngo_status.py --suspend "NGO Name"

# Show details
python manage_ngo_status.py --details "NGO Name"
```

Save this for quick reference! 📋
