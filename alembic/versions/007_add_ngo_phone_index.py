"""Add index on NGO phone_number for faster login

Revision ID: 007
Revises: 006
Create Date: 2024-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '007'
down_revision = '006'
branch_labels = None
depends_on = None


def upgrade():
    """Add index on NGO phone_number column for faster authentication queries"""
    # Create index on phone_number for faster login queries
    op.create_index('idx_ngo_phone_number', 'ngos', ['phone_number'])
    
    # Also add index on email for potential future use
    op.create_index('idx_ngo_email', 'ngos', ['email'])


def downgrade():
    """Remove indexes"""
    op.drop_index('idx_ngo_email', table_name='ngos')
    op.drop_index('idx_ngo_phone_number', table_name='ngos')
