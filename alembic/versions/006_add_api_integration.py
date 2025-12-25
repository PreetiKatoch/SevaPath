"""Add API integration tables

Revision ID: 006
Revises: 005
Create Date: 2024-12-09

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '006'
down_revision = '005'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create api_keys table
    op.create_table(
        'api_keys',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id'), nullable=False),
        sa.Column('key_hash', sa.String(255), nullable=False, unique=True),
        sa.Column('key_prefix', sa.String(20), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.String(500)),
        sa.Column('is_active', sa.Boolean, nullable=False),
        sa.Column('rate_limit_per_minute', sa.Integer, nullable=False),
        sa.Column('rate_limit_per_hour', sa.Integer, nullable=False),
        sa.Column('last_used_at', sa.Date),
        sa.Column('total_requests', sa.Integer, nullable=False),
        sa.Column('expires_at', sa.Date),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False)
    )
    
    # Create indexes separately for SQLite compatibility
    op.create_index('ix_api_keys_ngo_id', 'api_keys', ['ngo_id'])
    op.create_index('ix_api_keys_key_hash', 'api_keys', ['key_hash'])
    
    # Create webhooks table
    op.create_table(
        'webhooks',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id'), nullable=False),
        sa.Column('url', sa.String(500), nullable=False),
        sa.Column('secret', sa.String(255), nullable=False),
        sa.Column('events', sa.JSON, nullable=False),
        sa.Column('is_active', sa.Boolean, nullable=False),
        sa.Column('max_retries', sa.Integer, nullable=False),
        sa.Column('retry_delay_seconds', sa.Integer, nullable=False),
        sa.Column('total_deliveries', sa.Integer, nullable=False),
        sa.Column('failed_deliveries', sa.Integer, nullable=False),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False)
    )
    
    # Create indexes separately for SQLite compatibility
    op.create_index('ix_webhooks_ngo_id', 'webhooks', ['ngo_id'])
    
    # Create webhook_deliveries table
    op.create_table(
        'webhook_deliveries',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('webhook_id', sa.String(36), sa.ForeignKey('webhooks.id'), nullable=False),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('payload', sa.JSON, nullable=False),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('attempt_count', sa.Integer, nullable=False),
        sa.Column('response_status_code', sa.Integer),
        sa.Column('response_body', sa.String(2000)),
        sa.Column('error_message', sa.String(1000)),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False)
    )
    
    # Create indexes separately for SQLite compatibility
    op.create_index('ix_webhook_deliveries_webhook_id', 'webhook_deliveries', ['webhook_id'])


def downgrade() -> None:
    # Drop indexes first
    op.drop_index('ix_webhook_deliveries_webhook_id', 'webhook_deliveries')
    op.drop_index('ix_webhooks_ngo_id', 'webhooks')
    op.drop_index('ix_api_keys_key_hash', 'api_keys')
    op.drop_index('ix_api_keys_ngo_id', 'api_keys')
    
    # Drop tables
    op.drop_table('webhook_deliveries')
    op.drop_table('webhooks')
    op.drop_table('api_keys')
