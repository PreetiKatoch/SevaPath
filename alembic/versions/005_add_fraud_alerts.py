"""Add fraud alerts table

Revision ID: 005
Revises: 004
Create Date: 2024-12-09

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '005'
down_revision = '004'
branch_labels = None
depends_on = None


def upgrade():
    """Create fraud_alerts table"""
    op.create_table(
        'fraud_alerts',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('alert_type', sa.Enum(
            'invalid_qr_code',
            'invalid_vpa',
            'impersonation_detected',
            'unregistered_identifier',
            'suspicious_similarity',
            name='fraudalerttype'
        ), nullable=False),
        sa.Column('ngo_id', sa.String(36), nullable=True),
        sa.Column('suspicious_identifier', sa.String(500), nullable=False),
        sa.Column('identifier_type', sa.String(50), nullable=False),
        sa.Column('confidence_score', sa.String(20), nullable=False),
        sa.Column('details', sa.JSON, default=dict),
        sa.Column('similar_to_ngo_id', sa.String(36), nullable=True),
        sa.Column('similar_to_identifier', sa.String(500), nullable=True),
        sa.Column('status', sa.Enum(
            'active',
            'investigating',
            'resolved',
            'false_positive',
            name='fraudalertstatus'
        ), nullable=False, server_default='active'),
        sa.Column('notification_sent', sa.Boolean, default=False),
        sa.Column('notification_sent_at', sa.DateTime, nullable=True),
        sa.Column('resolved_at', sa.DateTime, nullable=True),
        sa.Column('resolved_by', sa.String(36), nullable=True),
        sa.Column('resolution_notes', sa.String(2000), nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    
    # Create indexes
    op.create_index('ix_fraud_alerts_alert_type', 'fraud_alerts', ['alert_type'])
    op.create_index('ix_fraud_alerts_ngo_id', 'fraud_alerts', ['ngo_id'])
    op.create_index('ix_fraud_alerts_status', 'fraud_alerts', ['status'])
    op.create_index('ix_fraud_alerts_created_at', 'fraud_alerts', ['created_at'])


def downgrade():
    """Drop fraud_alerts table"""
    op.drop_index('ix_fraud_alerts_created_at', 'fraud_alerts')
    op.drop_index('ix_fraud_alerts_status', 'fraud_alerts')
    op.drop_index('ix_fraud_alerts_ngo_id', 'fraud_alerts')
    op.drop_index('ix_fraud_alerts_alert_type', 'fraud_alerts')
    op.drop_table('fraud_alerts')
    
    # Drop enums
    op.execute('DROP TYPE IF EXISTS fraudalerttype')
    op.execute('DROP TYPE IF EXISTS fraudalertstatus')
