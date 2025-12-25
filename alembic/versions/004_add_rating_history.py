"""Add rating history table

Revision ID: 004
Revises: 003
Create Date: 2024-12-09

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create rating_history table"""
    op.create_table(
        'rating_history',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id'), nullable=False),
        sa.Column('overall', sa.Float(), nullable=False),
        sa.Column('compliance', sa.Float(), nullable=False),
        sa.Column('efficiency', sa.Float(), nullable=False),
        sa.Column('transparency', sa.Float(), nullable=False),
        sa.Column('legal_history', sa.Float(), nullable=False),
        sa.Column('calculated_at', sa.Date(), nullable=False),
        sa.Column('calculation_metadata', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), onupdate=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )
    
    # Create indexes
    op.create_index('ix_rating_history_ngo_id', 'rating_history', ['ngo_id'])
    op.create_index('ix_rating_history_calculated_at', 'rating_history', ['calculated_at'])


def downgrade() -> None:
    """Drop rating_history table"""
    op.drop_index('ix_rating_history_calculated_at', 'rating_history')
    op.drop_index('ix_rating_history_ngo_id', 'rating_history')
    op.drop_table('rating_history')
