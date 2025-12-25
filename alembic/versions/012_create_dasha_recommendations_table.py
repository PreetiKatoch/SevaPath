"""Create dasha_recommendations table

Revision ID: 012
Revises: 011
Create Date: 2025-12-22 20:05:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSON


# revision identifiers, used by Alembic.
revision = '012'
down_revision = '011'
branch_labels = None
depends_on = None


def upgrade():
    """Create dasha_recommendations table with indexes and foreign keys"""
    op.create_table(
        'dasha_recommendations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('donor_id', sa.String(36), nullable=False),
        sa.Column('mahadasha_planet', sa.String(50), nullable=False),
        sa.Column('antardasha_planet', sa.String(50), nullable=True),
        sa.Column('remedy_item_name', sa.String(200), nullable=False),
        sa.Column('remedy_item_quantity', sa.String(100), nullable=True),
        sa.Column('remedy_item_unit', sa.String(50), nullable=True),
        sa.Column('equivalent_amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('currency', sa.String(3), nullable=False, server_default='INR'),
        sa.Column('recommended_cause', sa.String(100), nullable=True),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('auspicious_dates', JSON, nullable=True),
        sa.Column('priority', sa.Integer, nullable=False, server_default='0'),
        sa.Column('is_active', sa.Boolean, nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('expires_at', sa.DateTime, nullable=True),
    )
    
    # Add foreign key constraint
    op.create_foreign_key(
        'fk_dasha_recommendations_donor_id',
        'dasha_recommendations', 'donors',
        ['donor_id'], ['id'],
        ondelete='CASCADE'
    )
    
    # Add indexes for performance
    op.create_index(
        'idx_dasha_recommendations_donor_active',
        'dasha_recommendations',
        ['donor_id', 'is_active']
    )
    
    op.create_index(
        'idx_dasha_recommendations_planets',
        'dasha_recommendations',
        ['mahadasha_planet', 'antardasha_planet']
    )


def downgrade():
    """Drop dasha_recommendations table"""
    op.drop_index('idx_dasha_recommendations_planets')
    op.drop_index('idx_dasha_recommendations_donor_active')
    op.drop_constraint('fk_dasha_recommendations_donor_id', 'dasha_recommendations', type_='foreignkey')
    op.drop_table('dasha_recommendations')
