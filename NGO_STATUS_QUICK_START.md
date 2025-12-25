# NGO Status Management - Quick Start

## TL;DR

```bash
# List all NGOs
python manage_ngo_status.py --list

# Approve all NGOs (fastest way to test search)
python manage_ngo_status.py --approve-all

# Approve specific NGO
python manage_ngo_status.py --approve "NGO Name"
```

## Why You Need This

**Problem**: After registering NGOs, they don't appear in search results.

**Reason**: NGOs start with status `PENDING` and only `APPROVED` NGOs appear in search.

**Solution**: Use this script to approve NGOs for testing.

## Most Common Use Case

### Make NGOs Searchable

1. **Register some NGOs**:
   - Go to: `http://localhost:8000/ngo-portal/register.html`
   - Fill in the form and submit
   - Repeat for multiple NGOs

2. **Approve all NGOs**:
   ```bash
   python manage_ngo_status.py --approve-all
   ```

3. **Test search**:
   - Go to: `http://localhost:8000/search.html`
   - Click "Search"
   - You should now see all approved NGOs!

## Commands Cheat Sheet

| Command | What It Does |
|---------|-------------|
| `--list` | Show all NGOs with their status |
| `--approve "Name"` | Approve an NGO (makes it searchable) |
| `--approve-all` | Approve all pending NGOs at once |
| `--reject "Name"` | Reject an NGO |
| `--suspend "Name"` | Suspend an NGO |
| `--pending "Name"` | Set NGO back to pending |
| `--details "Name"` | Show full NGO information |

## Status Meanings

- **PENDING** 🟡 - Waiting for approval, not searchable
- **APPROVED** 🟢 - Active and searchable, can receive donations
- **REJECTED** 🔴 - Application rejected, not searchable
- **SUSPENDED** 🟠 - Temporarily suspended, not searchable

## Examples

### Example 1: Quick Setup for Testing
```bash
# 1. List NGOs to see what you have
python manage_ngo_status.py --list

# 2. Approve all at once
python manage_ngo_status.py --approve-all

# 3. Done! All NGOs are now searchable
```

### Example 2: Approve Specific NGO
```bash
# By name (partial match works)
python manage_ngo_status.py --approve "Save"

# By phone number
python manage_ngo_status.py --approve "+919876543210"
```

### Example 3: Test Status Workflow
```bash
# 1. Approve an NGO
python manage_ngo_status.py --approve "Test NGO"

# 2. Verify it appears in search
# Go to http://localhost:8000/search.html

# 3. Suspend it
python manage_ngo_status.py --suspend "Test NGO"

# 4. Verify it disappears from search

# 5. Re-approve it
python manage_ngo_status.py --approve "Test NGO"
```

## Troubleshooting

### No NGOs to approve?
Create NGOs first:
1. Go to: `http://localhost:8000/ngo-portal/register.html`
2. Fill in the registration form
3. Submit

### NGO not found?
- Check spelling: `python manage_ngo_status.py --list`
- Use phone number instead of name
- Name matching is case-insensitive

### Still not appearing in search?
- Verify status: `python manage_ngo_status.py --details "NGO Name"`
- Should show: `Status: APPROVED`
- Clear browser cache
- Check browser console for errors

## Full Documentation

For complete documentation, see: `NGO_STATUS_MANAGEMENT.md`

## That's It!

You now have everything you need to manage NGO status for testing. The most common command you'll use is:

```bash
python manage_ngo_status.py --approve-all
```

This makes all NGOs searchable instantly. Happy testing! 🚀
