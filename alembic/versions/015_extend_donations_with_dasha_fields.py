"""Extend donations tables with dasha fields

Revision ID: 015
Revises: 014
Create Date: 2025-12-22 20:20:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '015'
down_revision = '014'
branch_labels = None
depends_on = None


def upgrade():
    """Add dasha fields to donations, recurring_donations, and scheduled_donations tables"""
    
    # Add dasha fields to donations table
    op.add_column('donations', sa.Column('dasha_planet', sa.String(50), nullable=True))
    op.add_column('donations', sa.Column('is_dasha_remedy', sa.Boolean, nullable=False, server_default='false'))
    op.add_column('donations', sa.Column('remedy_item_name', sa.String(200), nullable=True))
    
    # Add dasha fields to recurring_donations table
    op.add_column('recurring_donations', sa.Column('dasha_planet', sa.String(50), nullable=True))
    op.add_column('recurring_donations', sa.Column('is_dasha_remedy', sa.Boolean, nullable=False, server_default='false'))
    
    # Add dasha fields to scheduled_donations table
    op.add_column('scheduled_donations', sa.Column('dasha_planet', sa.String(50), nullable=True))
    op.add_column('scheduled_donations', sa.Column('is_dasha_remedy', sa.Boolean, nullable=False, server_default='false'))
    op.add_column('scheduled_donations', sa.Column('is_auspicious_date', sa.Boolean, nullable=False, server_default='false'))


def downgrade():
    """Remove dasha fields from donations tables"""
    
    # Remove from scheduled_donations
    op.drop_column('scheduled_donations', 'is_auspicious_date')
    op.drop_column('scheduled_donations', 'is_dasha_remedy')
    op.drop_column('scheduled_donations', 'dasha_planet')
    
    # Remove from recurring_donations
    op.drop_column('recurring_donations', 'is_dasha_remedy')
    op.drop_column('recurring_donations', 'dasha_planet')
    
    # Remove from donations
    op.drop_column('donations', 'remedy_item_name')
    op.drop_column('donations', 'is_dasha_remedy')
    op.drop_column('donations', 'dasha_planet')
