"""Create ngo_dasha_tags table

Revision ID: 014
Revises: 013
Create Date: 2025-12-22 20:15:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSON


# revision identifiers, used by Alembic.
revision = '014'
down_revision = '013'
branch_labels = None
depends_on = None


def upgrade():
    """Create ngo_dasha_tags table with indexes and foreign keys"""
    op.create_table(
        'ngo_dasha_tags',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('ngo_id', sa.String(36), nullable=False),
        sa.Column('planet', sa.String(50), nullable=False),
        sa.Column('remedy_types', JSON, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False),
    )
    
    # Add foreign key constraint
    op.create_foreign_key(
        'fk_ngo_dasha_tags_ngo_id',
        'ngo_dasha_tags', 'ngos',
        ['ngo_id'], ['id'],
        ondelete='CASCADE'
    )
    
    # Add indexes for performance
    op.create_index(
        'idx_ngo_dasha_tags_ngo_planet',
        'ngo_dasha_tags',
        ['ngo_id', 'planet']
    )
    
    op.create_index(
        'idx_ngo_dasha_tags_planet',
        'ngo_dasha_tags',
        ['planet']
    )


def downgrade():
    """Drop ngo_dasha_tags table"""
    op.drop_index('idx_ngo_dasha_tags_planet')
    op.drop_index('idx_ngo_dasha_tags_ngo_planet')
    op.drop_constraint('fk_ngo_dasha_tags_ngo_id', 'ngo_dasha_tags', type_='foreignkey')
    op.drop_table('ngo_dasha_tags')
