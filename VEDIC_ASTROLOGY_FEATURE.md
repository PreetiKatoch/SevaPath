# Vedic Astrology Donation Feature - Implementation Guide

## Overview

This feature allows donors to receive personalized donation recommendations based on their Hindu Grah Dasha (planetary periods) using Vedic astrology calculations.

## Feature Description

**What it does:**
- Calculates donor's current Mahadasha and Antardasha
- Provides donation recommendations to remedy negative planetary influences
- Suggests specific causes, amounts, and timing for donations
- Stores birth details securely in donor profile

**User Flow:**
1. Donor enters date of birth and time of birth in profile
2. System calculates current dasha periods using vedicastro
3. System provides personalized donation recommendations
4. Donor can view and follow recommendations
5. System tracks donations made for dasha remedies

---

## Technical Implementation

### 1. Install vedicastro Library

```bash
pip install vedicastro
```

Add to `requirements.txt`:
```
vedicastro==0.1.0  # or latest version
```

### 2. Database Schema Changes

**Add fields to donors table:**

```python
# Migration: alembic/versions/011_add_birth_details.py
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.add_column('donors', sa.Column('date_of_birth', sa.Date(), nullable=True))
    op.add_column('donors', sa.Column('time_of_birth', sa.Time(), nullable=True))
    op.add_column('donors', sa.Column('place_of_birth', sa.String(200), nullable=True))
    op.add_column('donors', sa.Column('birth_latitude', sa.Float(), nullable=True))
    op.add_column('donors', sa.Column('birth_longitude', sa.Float(), nullable=True))
    op.add_column('donors', sa.Column('current_mahadasha', sa.String(50), nullable=True))
    op.add_column('donors', sa.Column('current_antardasha', sa.String(50), nullable=True))
    op.add_column('donors', sa.Column('dasha_last_calculated', sa.DateTime(), nullable=True))

def downgrade():
    op.drop_column('donors', 'dasha_last_calculated')
    op.drop_column('donors', 'current_antardasha')
    op.drop_column('donors', 'current_mahadasha')
    op.drop_column('donors', 'birth_longitude')
    op.drop_column('donors', 'birth_latitude')
    op.drop_column('donors', 'place_of_birth')
    op.drop_column('donors', 'time_of_birth')
    op.drop_column('donors', 'date_of_birth')
```

**Create dasha_recommendations table:**

```python
# Migration: alembic/versions/012_create_dasha_recommendations.py
def upgrade():
    op.create_table(
        'dasha_recommendations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('donor_id', sa.String(36), sa.ForeignKey('donors.id'), nullable=False),
        sa.Column('mahadasha_planet', sa.String(50), nullable=False),
        sa.Column('antardasha_planet', sa.String(50), nullable=True),
        sa.Column('recommendation_type', sa.String(50), nullable=False),
        sa.Column('recommended_cause', sa.String(100), nullable=True),
        sa.Column('recommended_amount_min', sa.Float(), nullable=True),
        sa.Column('recommended_amount_max', sa.Float(), nullable=True),
        sa.Column('recommended_days', sa.JSON(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
    )
```

### 3. Update Donor Model

**File: `src/models/donor.py`**

Add new fields (see migration above for column definitions)

### 4. Create Vedic Astrology Service

**File: `src/services/vedic_astrology_service.py`**

This service will handle all dasha calculations and recommendations.

### 5. Create API Endpoints

**File: `src/api/vedic_astrology.py`**

Endpoints for:
- Update birth details
- Get current dasha
- Get donation recommendations
- Track dasha-based donations

### 6. Update Donor Schema

**File: `src/schemas/donor.py`**

Add birth detail fields to request/response schemas

---

## Implementation Files

I'll create the implementation files in the next steps. This is a complex feature that requires:

1. Database migrations
2. Service layer for astrology calculations
3. API endpoints
4. Frontend integration
5. Testing

Would you like me to proceed with creating all the implementation files?

**Estimated Development Time:** 2-3 weeks
**Complexity:** Medium-High
**Dependencies:** vedicastro library

**Note:** This feature adds spiritual/cultural value but requires careful implementation of astrological calculations.
