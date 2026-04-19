"""cleanup deprecated ngo_dasha_tags table

Revision ID: 017
Revises: 016
Create Date: 2026-03-19 07:15:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '017'
down_revision = '016'
branch_labels = None
depends_on = None


def upgrade():
    """Drop deprecated ngo_dasha_tags table"""
    # Drop the table
    op.drop_table('ngo_dasha_tags')


def downgrade():
    """Recreate ngo_dasha_tags table if needed"""
    # Recreate the table structure for rollback
    op.create_table(
        'ngo_dasha_tags',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('ngo_id', sa.String(length=36), nullable=False),
        sa.Column('planet', sa.String(length=50), nullable=False),
        sa.Column('remedy_types', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['ngo_id'], ['ngos.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Recreate indexes
    op.create_index('idx_ngo_planet', 'ngo_dasha_tags', ['ngo_id', 'planet'], unique=False)
    op.create_index(op.f('ix_ngo_dasha_tags_ngo_id'), 'ngo_dasha_tags', ['ngo_id'], unique=False)
    op.create_index(op.f('ix_ngo_dasha_tags_planet'), 'ngo_dasha_tags', ['planet'], unique=False)
