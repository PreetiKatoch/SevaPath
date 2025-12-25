"""Remove unique constraints from encrypted fields

Revision ID: 009
Revises: 008
Create Date: 2025-12-22

Fernet encryption is non-deterministic, meaning the same plaintext
produces different ciphertext each time. Therefore, UNIQUE constraints
on encrypted fields don't work as intended and cause registration failures.

The application code handles uniqueness checks by decrypting and comparing values.
"""
from alembic import op


# revision identifiers
revision = '009'
down_revision = '008'
branch_labels = None
depends_on = None


def upgrade():
    """Remove unique constraints from encrypted PII fields"""
    # Drop unique constraints on encrypted fields
    op.drop_constraint('donors_pan_encrypted_key', 'donors', type_='unique')
    op.drop_constraint('donors_aadhaar_encrypted_key', 'donors', type_='unique')


def downgrade():
    """Restore unique constraints (not recommended)"""
    # Note: This will fail if there are duplicate encrypted values
    op.create_unique_constraint('donors_pan_encrypted_key', 'donors', ['pan_encrypted'])
    op.create_unique_constraint('donors_aadhaar_encrypted_key', 'donors', ['aadhaar_encrypted'])
