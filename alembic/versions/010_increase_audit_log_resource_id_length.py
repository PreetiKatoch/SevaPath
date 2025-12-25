"""Increase audit_log resource_id length for session tokens

Revision ID: 010
Revises: 009
Create Date: 2025-12-22 17:20:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '010'
down_revision = '009'
branch_labels = None
depends_on = None


def upgrade():
    """Increase resource_id column length to accommodate session tokens"""
    # Session tokens are typically 44 characters (base64 encoded)
    # Increase from VARCHAR(36) to VARCHAR(100) to be safe
    op.alter_column('audit_logs', 'resource_id',
                    existing_type=sa.String(36),
                    type_=sa.String(100),
                    existing_nullable=True)


def downgrade():
    """Revert resource_id column length back to 36"""
    op.alter_column('audit_logs', 'resource_id',
                    existing_type=sa.String(100),
                    type_=sa.String(36),
                    existing_nullable=True)
