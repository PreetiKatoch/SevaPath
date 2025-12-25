"""Add authentication fields to NGO table

Revision ID: 003
Revises: 002
Create Date: 2024-12-09

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add password_hash and is_active fields to NGO table"""
    op.add_column('ngos', sa.Column('password_hash', sa.String(255), nullable=True))
    op.add_column('ngos', sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'))


def downgrade() -> None:
    """Remove password_hash and is_active fields from NGO table"""
    op.drop_column('ngos', 'is_active')
    op.drop_column('ngos', 'password_hash')

