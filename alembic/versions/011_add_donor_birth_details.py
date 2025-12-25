"""Add birth details and dasha fields to donors table

Revision ID: 011
Revises: 010
Create Date: 2025-12-22 20:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '011'
down_revision = '010'
branch_labels = None
depends_on = None


def upgrade():
    """Add birth details and dasha calculation fields to donors table"""
    # Birth details (encrypted fields will store encrypted data)
    op.add_column('donors', sa.Column('date_of_birth_encrypted', sa.String(500), nullable=True))
    op.add_column('donors', sa.Column('time_of_birth_encrypted', sa.String(500), nullable=True))
    op.add_column('donors', sa.Column('place_of_birth', sa.String(200), nullable=True))
    op.add_column('donors', sa.Column('birth_latitude', sa.Float, nullable=True))
    op.add_column('donors', sa.Column('birth_longitude', sa.Float, nullable=True))
    
    # Current dasha periods
    op.add_column('donors', sa.Column('current_mahadasha', sa.String(50), nullable=True))
    op.add_column('donors', sa.Column('current_antardasha', sa.String(50), nullable=True))
    
    # Dasha period dates
    op.add_column('donors', sa.Column('mahadasha_start_date', sa.Date, nullable=True))
    op.add_column('donors', sa.Column('mahadasha_end_date', sa.Date, nullable=True))
    op.add_column('donors', sa.Column('antardasha_start_date', sa.Date, nullable=True))
    op.add_column('donors', sa.Column('antardasha_end_date', sa.Date, nullable=True))
    
    # Calculation tracking
    op.add_column('donors', sa.Column('dasha_last_calculated', sa.DateTime, nullable=True))


def downgrade():
    """Remove birth details and dasha fields from donors table"""
    op.drop_column('donors', 'dasha_last_calculated')
    op.drop_column('donors', 'antardasha_end_date')
    op.drop_column('donors', 'antardasha_start_date')
    op.drop_column('donors', 'mahadasha_end_date')
    op.drop_column('donors', 'mahadasha_start_date')
    op.drop_column('donors', 'current_antardasha')
    op.drop_column('donors', 'current_mahadasha')
    op.drop_column('donors', 'birth_longitude')
    op.drop_column('donors', 'birth_latitude')
    op.drop_column('donors', 'place_of_birth')
    op.drop_column('donors', 'time_of_birth_encrypted')
    op.drop_column('donors', 'date_of_birth_encrypted')
