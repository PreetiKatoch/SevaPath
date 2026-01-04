"""Initial schema with all core models

Revision ID: 001
Revises: 
Create Date: 2024-12-09 10:19:31

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create all tables for the NGO donation platform"""
    
    # Create ENUM types if they don't exist
    # This makes migrations idempotent and prevents "already exists" errors
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE languageenum AS ENUM ('en', 'hi', 'ta', 'te', 'bn', 'mr', 'gu', 'kn', 'ml', 'pa');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE ngostatus AS ENUM ('pending', 'approved', 'rejected', 'suspended');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE campaignstatus AS ENUM ('active', 'completed', 'cancelled');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE recurringfrequency AS ENUM ('monthly', 'quarterly', 'yearly');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE recurringstatus AS ENUM ('active', 'paused', 'cancelled', 'failed');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE paymentmethod AS ENUM ('google_pay', 'paytm', 'amazon_pay', 'upi_vpa', 'credit_card', 'debit_card', 'net_banking');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE donationstatus AS ENUM ('pending', 'processing', 'completed', 'failed', 'refunded', 'cancelled');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE actiontype AS ENUM (
                'verification_lookup', 'consent_capture', 'receipt_issuance', 'data_access',
                'payment_processed', 'ngo_approved', 'ngo_rejected', 'exception_created',
                'exception_resolved', 'donor_registered', 'donor_login', 'donor_logout',
                'password_reset', 'privacy_settings_updated', 'campaign_created', 'campaign_updated',
                'fraud_alert_generated', 'dispute_created', 'dispute_resolved'
            );
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE userrole AS ENUM ('donor', 'ngo_admin', 'compliance_officer', 'system_admin', 'system');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    # Create donors table
    op.create_table(
        'donors',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('pan_encrypted', sa.String(500), nullable=False, unique=True),
        sa.Column('aadhaar_encrypted', sa.String(500), nullable=False, unique=True),
        sa.Column('email_encrypted', sa.String(500), nullable=False),
        sa.Column('phone_number_encrypted', sa.String(500), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('address', sa.String(500)),
        sa.Column('share_contact_with_ngos', sa.Boolean, default=False, nullable=False),
        sa.Column('share_contact_with_third_parties', sa.Boolean, default=False, nullable=False),
        sa.Column('allow_marketing_communications', sa.Boolean, default=False, nullable=False),
        sa.Column('preferred_language', sa.Enum('en', 'hi', 'ta', 'te', 'bn', 'mr', 'gu', 'kn', 'ml', 'pa', name='languageenum'), default='en', nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean, default=False, nullable=False),
        sa.Column('is_verified', sa.Boolean, default=False, nullable=False),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    op.create_index('ix_donors_id', 'donors', ['id'])
    
    # Create ngos table
    op.create_table(
        'ngos',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('registration_number', sa.String(100), nullable=False, unique=True),
        sa.Column('pan', sa.String(20), nullable=False, unique=True),
        sa.Column('name', sa.String(300), nullable=False),
        sa.Column('description', sa.String(2000)),
        sa.Column('address', sa.String(500)),
        sa.Column('city', sa.String(100), nullable=False),
        sa.Column('state', sa.String(100), nullable=False),
        sa.Column('phone_number', sa.String(20), nullable=False),
        sa.Column('email', sa.String(255)),
        sa.Column('website', sa.String(255)),
        sa.Column('causes', sa.JSON, nullable=False),
        sa.Column('bank_account', sa.JSON, nullable=False),
        sa.Column('rating_overall', sa.Float, default=0.0),
        sa.Column('rating_compliance', sa.Float, default=0.0),
        sa.Column('rating_efficiency', sa.Float, default=0.0),
        sa.Column('rating_transparency', sa.Float, default=0.0),
        sa.Column('rating_legal_history', sa.Float, default=0.0),
        sa.Column('rating_last_updated', sa.Date),
        sa.Column('compliance_certificates', sa.JSON),
        sa.Column('legal_disputes', sa.JSON),
        sa.Column('status', sa.Enum('pending', 'approved', 'rejected', 'suspended', name='ngostatus'), default='pending', nullable=False),
        sa.Column('verified_at', sa.Date),
        sa.Column('verified_by', sa.String(36)),
        sa.Column('official_qr_codes', sa.JSON),
        sa.Column('official_vpas', sa.JSON),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    op.create_index('ix_ngos_id', 'ngos', ['id'])
    op.create_index('ix_ngos_name', 'ngos', ['name'])
    op.create_index('ix_ngos_city', 'ngos', ['city'])
    op.create_index('ix_ngos_state', 'ngos', ['state'])
    op.create_index('ix_ngos_status', 'ngos', ['status'])
    
    # Create campaigns table
    op.create_table(
        'campaigns',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id'), nullable=False),
        sa.Column('name', sa.String(300), nullable=False),
        sa.Column('description', sa.String(2000)),
        sa.Column('cause', sa.String(100), nullable=False),
        sa.Column('target_amount', sa.Float, nullable=False),
        sa.Column('current_amount', sa.Float, default=0.0, nullable=False),
        sa.Column('start_date', sa.Date, nullable=False),
        sa.Column('end_date', sa.Date, nullable=False),
        sa.Column('status', sa.Enum('active', 'completed', 'cancelled', name='campaignstatus'), default='active', nullable=False),
        sa.Column('receipt_template_id', sa.String(36)),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    op.create_index('ix_campaigns_id', 'campaigns', ['id'])
    op.create_index('ix_campaigns_ngo_id', 'campaigns', ['ngo_id'])
    op.create_index('ix_campaigns_cause', 'campaigns', ['cause'])
    op.create_index('ix_campaigns_end_date', 'campaigns', ['end_date'])
    op.create_index('ix_campaigns_status', 'campaigns', ['status'])
    
    # Create recurring_donations table
    op.create_table(
        'recurring_donations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('donor_id', sa.String(36), sa.ForeignKey('donors.id'), nullable=False),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id'), nullable=False),
        sa.Column('campaign_id', sa.String(36), sa.ForeignKey('campaigns.id')),
        sa.Column('amount', sa.Float, nullable=False),
        sa.Column('currency', sa.String(3), default='INR', nullable=False),
        sa.Column('frequency', sa.Enum('monthly', 'quarterly', 'yearly', name='recurringfrequency'), nullable=False),
        sa.Column('next_payment_date', sa.Date, nullable=False),
        sa.Column('last_payment_date', sa.Date),
        sa.Column('status', sa.Enum('active', 'paused', 'cancelled', 'failed', name='recurringstatus'), default='active', nullable=False),
        sa.Column('failure_count', sa.Float, default=0, nullable=False),
        sa.Column('payment_method', sa.Enum('google_pay', 'paytm', 'amazon_pay', 'upi_vpa', 'credit_card', 'debit_card', 'net_banking', name='paymentmethod'), nullable=False),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    op.create_index('ix_recurring_donations_id', 'recurring_donations', ['id'])
    op.create_index('ix_recurring_donations_donor_id', 'recurring_donations', ['donor_id'])
    op.create_index('ix_recurring_donations_ngo_id', 'recurring_donations', ['ngo_id'])
    op.create_index('ix_recurring_donations_next_payment_date', 'recurring_donations', ['next_payment_date'])
    op.create_index('ix_recurring_donations_status', 'recurring_donations', ['status'])
    
    # Create receipts table
    op.create_table(
        'receipts',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('transaction_id', sa.String(100), nullable=False, unique=True),
        sa.Column('donor_id', sa.String(36), sa.ForeignKey('donors.id'), nullable=False),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id'), nullable=False),
        sa.Column('donor_pan', sa.String(20), nullable=False),
        sa.Column('donor_name', sa.String(200), nullable=False),
        sa.Column('ngo_name', sa.String(300), nullable=False),
        sa.Column('ngo_registration', sa.String(100), nullable=False),
        sa.Column('section_80g_number', sa.String(100)),
        sa.Column('section_12a_number', sa.String(100)),
        sa.Column('amount', sa.Float, nullable=False),
        sa.Column('currency', sa.String(3), default='INR', nullable=False),
        sa.Column('donation_date', sa.Date, nullable=False),
        sa.Column('financial_year', sa.String(10), nullable=False),
        sa.Column('receipt_file_url', sa.String(500)),
        sa.Column('receipt_file_path', sa.String(500)),
        sa.Column('template_id', sa.String(36)),
        sa.Column('language', sa.String(10), default='en'),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    op.create_index('ix_receipts_id', 'receipts', ['id'])
    op.create_index('ix_receipts_transaction_id', 'receipts', ['transaction_id'])
    op.create_index('ix_receipts_donor_id', 'receipts', ['donor_id'])
    op.create_index('ix_receipts_ngo_id', 'receipts', ['ngo_id'])
    
    # Create donations table
    op.create_table(
        'donations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('transaction_id', sa.String(100), nullable=False, unique=True),
        sa.Column('donor_id', sa.String(36), sa.ForeignKey('donors.id'), nullable=False),
        sa.Column('ngo_id', sa.String(36), sa.ForeignKey('ngos.id'), nullable=False),
        sa.Column('campaign_id', sa.String(36), sa.ForeignKey('campaigns.id')),
        sa.Column('recurring_donation_id', sa.String(36), sa.ForeignKey('recurring_donations.id')),
        sa.Column('amount', sa.Float, nullable=False),
        sa.Column('currency', sa.String(3), default='INR', nullable=False),
        sa.Column('payment_method', sa.Enum('google_pay', 'paytm', 'amazon_pay', 'upi_vpa', 'credit_card', 'debit_card', 'net_banking', name='paymentmethod'), nullable=False),
        sa.Column('payment_gateway', sa.String(50), nullable=False),
        sa.Column('payment_gateway_transaction_id', sa.String(100)),
        sa.Column('status', sa.Enum('pending', 'processing', 'completed', 'failed', 'refunded', 'cancelled', name='donationstatus'), default='pending', nullable=False),
        sa.Column('receipt_id', sa.String(36), sa.ForeignKey('receipts.id')),
        sa.Column('is_recurring', sa.Boolean, default=False, nullable=False),
        sa.Column('is_anonymous', sa.Boolean, default=False, nullable=False),
        sa.Column('payment_metadata', sa.JSON),
        sa.Column('completed_at', sa.Date),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    op.create_index('ix_donations_id', 'donations', ['id'])
    op.create_index('ix_donations_transaction_id', 'donations', ['transaction_id'])
    op.create_index('ix_donations_donor_id', 'donations', ['donor_id'])
    op.create_index('ix_donations_ngo_id', 'donations', ['ngo_id'])
    op.create_index('ix_donations_campaign_id', 'donations', ['campaign_id'])
    op.create_index('ix_donations_status', 'donations', ['status'])
    
    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('action_type', sa.Enum(
            'verification_lookup', 'consent_capture', 'receipt_issuance', 'data_access',
            'payment_processed', 'ngo_approved', 'ngo_rejected', 'exception_created',
            'exception_resolved', 'donor_registered', 'donor_login', 'donor_logout',
            'password_reset', 'privacy_settings_updated', 'campaign_created', 'campaign_updated',
            'fraud_alert_generated', 'dispute_created', 'dispute_resolved',
            name='actiontype'
        ), nullable=False),
        sa.Column('user_id', sa.String(36)),
        sa.Column('user_role', sa.Enum('donor', 'ngo_admin', 'compliance_officer', 'system_admin', 'system', name='userrole'), nullable=False),
        sa.Column('resource_type', sa.String(50)),
        sa.Column('resource_id', sa.String(36)),
        sa.Column('details', sa.JSON),
        sa.Column('ip_address', sa.String(45)),
        sa.Column('user_agent', sa.String(500)),
        sa.Column('timestamp', sa.DateTime, nullable=False),
    )
    op.create_index('ix_audit_logs_id', 'audit_logs', ['id'])
    op.create_index('ix_audit_logs_action_type', 'audit_logs', ['action_type'])
    op.create_index('ix_audit_logs_user_id', 'audit_logs', ['user_id'])
    op.create_index('ix_audit_logs_user_role', 'audit_logs', ['user_role'])
    op.create_index('ix_audit_logs_resource_type', 'audit_logs', ['resource_type'])
    op.create_index('ix_audit_logs_resource_id', 'audit_logs', ['resource_id'])
    op.create_index('ix_audit_logs_timestamp', 'audit_logs', ['timestamp'])


def downgrade() -> None:
    """Drop all tables"""
    op.drop_table('audit_logs')
    op.drop_table('donations')
    op.drop_table('receipts')
    op.drop_table('recurring_donations')
    op.drop_table('campaigns')
    op.drop_table('ngos')
    op.drop_table('donors')
    
    # Drop enums
    op.execute('DROP TYPE IF EXISTS actiontype')
    op.execute('DROP TYPE IF EXISTS userrole')
    op.execute('DROP TYPE IF EXISTS donationstatus')
    op.execute('DROP TYPE IF EXISTS paymentmethod')
    op.execute('DROP TYPE IF EXISTS recurringstatus')
    op.execute('DROP TYPE IF EXISTS recurringfrequency')
    op.execute('DROP TYPE IF EXISTS campaignstatus')
    op.execute('DROP TYPE IF EXISTS ngostatus')
    op.execute('DROP TYPE IF EXISTS languageenum')
