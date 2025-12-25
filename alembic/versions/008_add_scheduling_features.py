"""Add scheduling features for donations

Revision ID: 008
Revises: 007
Create Date: 2024-12-18 10:00:00

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '008'
down_revision = '007'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add scheduling features to recurring donations and create scheduled_donations table"""
    
    # SQLite doesn't support ENUMs, so we use String columns with check constraints
    # Add new columns to recurring_donations table
    op.add_column(
        'recurring_donations',
        sa.Column('scheduling_type', sa.String(20), nullable=False, server_default='simple')
    )
    
    op.add_column(
        'recurring_donations',
        sa.Column('calendar_system', sa.String(20), nullable=False, server_default='gregorian')
    )
    
    op.add_column(
        'recurring_donations',
        sa.Column('scheduling_config', sa.JSON, nullable=True)
    )
    
    # Create scheduled_donations table
    op.create_table(
        'scheduled_donations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('donor_id', sa.String(36), sa.ForeignKey('donors.id'), nullable=False),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id'), nullable=False),
        sa.Column('campaign_id', sa.String(36), sa.ForeignKey('campaigns.id'), nullable=True),
        sa.Column('amount', sa.Float, nullable=False),
        sa.Column('currency', sa.String(3), server_default='INR', nullable=False),
        sa.Column('payment_method', sa.String(20), nullable=False),
        sa.Column('scheduled_date', sa.Date, nullable=False),
        sa.Column('calendar_system', sa.String(20), nullable=False, server_default='gregorian'),
        sa.Column('status', sa.String(20), nullable=False, server_default='scheduled'),
        sa.Column('donation_id', sa.String(36), sa.ForeignKey('donations.id'), nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    
    # Create indexes for performance
    op.create_index('ix_scheduled_donations_id', 'scheduled_donations', ['id'])
    op.create_index('ix_scheduled_donations_donor_id', 'scheduled_donations', ['donor_id'])
    op.create_index('ix_scheduled_donations_ngo_id', 'scheduled_donations', ['ngo_id'])
    op.create_index('ix_scheduled_donations_scheduled_date', 'scheduled_donations', ['scheduled_date'])
    op.create_index('ix_scheduled_donations_status', 'scheduled_donations', ['status'])


def downgrade() -> None:
    """Remove scheduling features"""
    
    # Drop scheduled_donations table
    op.drop_index('ix_scheduled_donations_status', 'scheduled_donations')
    op.drop_index('ix_scheduled_donations_scheduled_date', 'scheduled_donations')
    op.drop_index('ix_scheduled_donations_ngo_id', 'scheduled_donations')
    op.drop_index('ix_scheduled_donations_donor_id', 'scheduled_donations')
    op.drop_index('ix_scheduled_donations_id', 'scheduled_donations')
    op.drop_table('scheduled_donations')
    
    # Remove columns from recurring_donations
    op.drop_column('recurring_donations', 'scheduling_config')
    op.drop_column('recurring_donations', 'calendar_system')
    op.drop_column('recurring_donations', 'scheduling_type')
