"""Admin portal schema - add admin users, remedies, mappings, audit log, causes

Revision ID: 016
Revises: 015
Create Date: 2026-03-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '016'
down_revision = '015'
branch_labels = None
depends_on = None


def upgrade():
    """Add admin portal tables and modify existing tables"""
    
    # Create admin_users table
    op.create_table(
        'admin_users',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('username', sa.String(50), unique=True, nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('role', sa.String(20), nullable=False, server_default='super_admin'),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean, default=True, server_default='true'),
        sa.Column('last_login', sa.TIMESTAMP, nullable=True),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_admin_users_username', 'admin_users', ['username'])
    op.create_index('idx_admin_users_id', 'admin_users', ['id'])
    
    # Create remedies table
    op.create_table(
        'remedies',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('planet', sa.String(50), nullable=False),
        sa.Column('item', sa.String(100), nullable=False),
        sa.Column('quantity', sa.String(50), nullable=False),
        sa.Column('unit', sa.String(20), nullable=False),
        sa.Column('recipient_type', sa.String(100), nullable=True),
        sa.Column('base_price_inr', sa.Numeric(10, 2), nullable=False),
        sa.Column('priority', sa.Integer, default=1, server_default='1'),
        sa.Column('is_active', sa.Boolean, default=True, server_default='true'),
        sa.Column('created_by', sa.String(36), sa.ForeignKey('admin_users.id'), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.UniqueConstraint('planet', 'item', 'quantity', 'unit', name='uq_remedy_definition'),
        sa.CheckConstraint("planet IN ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu')", name='ck_remedy_planet'),
        sa.CheckConstraint('base_price_inr > 0', name='ck_remedy_price'),
        sa.CheckConstraint('priority BETWEEN 1 AND 99', name='ck_remedy_priority')
    )
    op.create_index('idx_remedies_id', 'remedies', ['id'])
    op.create_index('idx_remedies_planet', 'remedies', ['planet'], postgresql_where=sa.text('is_active = true'))
    op.create_index('idx_remedies_priority', 'remedies', ['priority'])
    
    # Create ngo_causes table
    op.create_table(
        'ngo_causes',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('cause_code', sa.String(50), unique=True, nullable=False),
        sa.Column('display_name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('is_active', sa.Boolean, default=True, server_default='true'),
        sa.Column('display_order', sa.Integer, default=1, server_default='1'),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_ngo_causes_id', 'ngo_causes', ['id'])
    op.create_index('idx_ngo_causes_active', 'ngo_causes', ['display_order'], postgresql_where=sa.text('is_active = true'))
    
    # Create ngo_remedy_mappings table
    op.create_table(
        'ngo_remedy_mappings',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id', ondelete='CASCADE'), nullable=False),
        sa.Column('remedy_id', sa.String(36), sa.ForeignKey('remedies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('status', sa.String(20), default='approved', server_default='approved'),
        sa.Column('mapped_by', sa.String(36), sa.ForeignKey('admin_users.id'), nullable=True),
        sa.Column('mapped_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('mapping_reason', sa.Text, nullable=False),
        sa.Column('is_active', sa.Boolean, default=True, server_default='true'),
        sa.UniqueConstraint('ngo_id', 'remedy_id', name='uq_ngo_remedy_mapping'),
        sa.CheckConstraint("status IN ('approved', 'pending', 'rejected')", name='ck_mapping_status')
    )
    op.create_index('idx_ngo_remedy_mappings_id', 'ngo_remedy_mappings', ['id'])
    op.create_index('idx_ngo_remedy_mappings_remedy', 'ngo_remedy_mappings', ['remedy_id'], postgresql_where=sa.text('is_active = true'))
    op.create_index('idx_ngo_remedy_mappings_ngo', 'ngo_remedy_mappings', ['ngo_id'], postgresql_where=sa.text('is_active = true'))
    
    # Create admin_audit_log table
    op.create_table(
        'admin_audit_log',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('admin_id', sa.String(36), sa.ForeignKey('admin_users.id'), nullable=True),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('entity_type', sa.String(50), nullable=False),
        sa.Column('entity_id', sa.String(36), nullable=False),
        sa.Column('old_value', postgresql.JSONB, nullable=True),
        sa.Column('new_value', postgresql.JSONB, nullable=True),
        sa.Column('reason', sa.Text, nullable=True),
        sa.Column('ip_address', sa.String(45), nullable=True),
        sa.Column('user_agent', sa.Text, nullable=True),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_admin_audit_log_id', 'admin_audit_log', ['id'])
    op.create_index('idx_admin_audit_log_entity', 'admin_audit_log', ['entity_type', 'entity_id'])
    op.create_index('idx_admin_audit_log_admin', 'admin_audit_log', ['admin_id'])
    op.create_index('idx_admin_audit_log_created', 'admin_audit_log', ['created_at'], postgresql_ops={'created_at': 'DESC'})
    
    # Modify ngos table - add KYC fields
    op.add_column('ngos', sa.Column('last_kyc_updated', sa.Date, nullable=True))
    op.add_column('ngos', sa.Column('kyc_status', sa.String(20), server_default='pending'))
    op.add_column('ngos', sa.Column('kyc_expiry_date', sa.Date, nullable=True))
    op.create_index('idx_ngos_kyc_expiry', 'ngos', ['kyc_expiry_date'], postgresql_where=sa.text("kyc_status = 'verified'"))
    
    # Modify donors table - add dasha source and KYC fields
    op.add_column('donors', sa.Column('dasha_source', sa.String(20), server_default='calculated'))
    op.add_column('donors', sa.Column('kyc_status', sa.String(20), nullable=True))
    op.add_column('donors', sa.Column('kyc_document_url', sa.Text, nullable=True))
    op.create_index('idx_donors_dasha_source', 'donors', ['dasha_source'])
    
    # Modify donations table - add fulfillment tracking fields
    op.add_column('donations', sa.Column('fulfillment_date', sa.Date, nullable=True))
    op.add_column('donations', sa.Column('fulfillment_date_actual', sa.Date, nullable=True))
    op.add_column('donations', sa.Column('fulfillment_status', sa.String(20), server_default='scheduled'))
    op.add_column('donations', sa.Column('fulfillment_proof_url', sa.Text, nullable=True))
    op.add_column('donations', sa.Column('dasha_source', sa.String(20), nullable=True))
    op.add_column('donations', sa.Column('remedy_id', sa.String(36), sa.ForeignKey('remedies.id'), nullable=True))
    op.create_index('idx_donations_fulfillment', 'donations', ['fulfillment_date', 'fulfillment_status'])
    op.create_index('idx_donations_remedy', 'donations', ['remedy_id'])


def downgrade():
    """Remove admin portal tables and modifications"""
    
    # Drop indexes and columns from donations
    op.drop_index('idx_donations_remedy', table_name='donations')
    op.drop_index('idx_donations_fulfillment', table_name='donations')
    op.drop_column('donations', 'remedy_id')
    op.drop_column('donations', 'dasha_source')
    op.drop_column('donations', 'fulfillment_proof_url')
    op.drop_column('donations', 'fulfillment_status')
    op.drop_column('donations', 'fulfillment_date_actual')
    op.drop_column('donations', 'fulfillment_date')
    
    # Drop indexes and columns from donors
    op.drop_index('idx_donors_dasha_source', table_name='donors')
    op.drop_column('donors', 'kyc_document_url')
    op.drop_column('donors', 'kyc_status')
    op.drop_column('donors', 'dasha_source')
    
    # Drop indexes and columns from ngos
    op.drop_index('idx_ngos_kyc_expiry', table_name='ngos')
    op.drop_column('ngos', 'kyc_expiry_date')
    op.drop_column('ngos', 'kyc_status')
    op.drop_column('ngos', 'last_kyc_updated')
    
    # Drop admin_audit_log table
    op.drop_index('idx_admin_audit_log_created', table_name='admin_audit_log')
    op.drop_index('idx_admin_audit_log_admin', table_name='admin_audit_log')
    op.drop_index('idx_admin_audit_log_entity', table_name='admin_audit_log')
    op.drop_index('idx_admin_audit_log_id', table_name='admin_audit_log')
    op.drop_table('admin_audit_log')
    
    # Drop ngo_remedy_mappings table
    op.drop_index('idx_ngo_remedy_mappings_ngo', table_name='ngo_remedy_mappings')
    op.drop_index('idx_ngo_remedy_mappings_remedy', table_name='ngo_remedy_mappings')
    op.drop_index('idx_ngo_remedy_mappings_id', table_name='ngo_remedy_mappings')
    op.drop_table('ngo_remedy_mappings')
    
    # Drop ngo_causes table
    op.drop_index('idx_ngo_causes_active', table_name='ngo_causes')
    op.drop_index('idx_ngo_causes_id', table_name='ngo_causes')
    op.drop_table('ngo_causes')
    
    # Drop remedies table
    op.drop_index('idx_remedies_priority', table_name='remedies')
    op.drop_index('idx_remedies_planet', table_name='remedies')
    op.drop_index('idx_remedies_id', table_name='remedies')
    op.drop_table('remedies')
    
    # Drop admin_users table
    op.drop_index('idx_admin_users_id', table_name='admin_users')
    op.drop_index('idx_admin_users_username', table_name='admin_users')
    op.drop_table('admin_users')
