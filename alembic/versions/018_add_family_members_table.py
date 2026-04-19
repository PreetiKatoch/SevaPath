"""Add family_members table with encrypted PII fields

Revision ID: 018
Revises: 017
Create Date: 2026-04-13 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = '018'
down_revision = '017'
branch_labels = None
depends_on = None


def upgrade():
    """Create family_members table and extend existing tables"""
    
    # Create relationship_type enum (idempotent)
    # Check if enum exists first, then create if it doesn't
    op.execute("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'relationshiptype') THEN
                CREATE TYPE relationshiptype AS ENUM (
                    'Child', 'Spouse', 'Parent', 'Sibling', 
                    'Grandparent', 'Grandchild', 'Other'
                );
            END IF;
        END $$;
    """)
    
    # Create the enum type object with create_type=False to prevent SQLAlchemy from trying to create it
    relationship_type_enum = postgresql.ENUM(
        'Child', 'Spouse', 'Parent', 'Sibling', 
        'Grandparent', 'Grandchild', 'Other',
        name='relationshiptype',
        create_type=False
    )
    
    # Create family_members table
    op.create_table(
        'family_members',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('donor_id', sa.String(36), nullable=False),
        
        # Encrypted PII fields (Fernet encryption)
        sa.Column('encrypted_name', sa.String(500), nullable=False),
        sa.Column('encrypted_birth_date', sa.String(500), nullable=False),
        sa.Column('encrypted_birth_time', sa.String(500), nullable=False),
        sa.Column('encrypted_birth_place', sa.String(500), nullable=False),
        
        # Non-encrypted fields
        sa.Column('relationship_type', relationship_type_enum, nullable=False),
        
        # Birth location coordinates (for dasha calculation)
        sa.Column('birth_latitude', sa.Float, nullable=True),
        sa.Column('birth_longitude', sa.Float, nullable=True),
        
        # Current Dasha periods
        sa.Column('current_mahadasha', sa.String(50), nullable=True),
        sa.Column('current_antardasha', sa.String(50), nullable=True),
        sa.Column('mahadasha_start_date', sa.Date, nullable=True),
        sa.Column('mahadasha_end_date', sa.Date, nullable=True),
        sa.Column('antardasha_start_date', sa.Date, nullable=True),
        sa.Column('antardasha_end_date', sa.Date, nullable=True),
        sa.Column('dasha_last_calculated', sa.DateTime, nullable=True),
        sa.Column('dasha_source', sa.String(20), nullable=True, server_default='calculated'),
        
        # Soft delete
        sa.Column('deleted_at', sa.DateTime, nullable=True),
        
        # Timestamps
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    
    # Add foreign key constraint to donors table
    op.create_foreign_key(
        'fk_family_members_donor_id',
        'family_members', 'donors',
        ['donor_id'], ['id'],
        ondelete='CASCADE'
    )
    
    # Create indexes for performance (Requirement 19.2)
    op.create_index(
        'idx_family_members_donor_id',
        'family_members',
        ['donor_id']
    )
    
    op.create_index(
        'idx_family_members_deleted_at',
        'family_members',
        ['deleted_at']
    )
    
    # Composite index for active family members query optimization
    op.create_index(
        'idx_family_members_donor_active',
        'family_members',
        ['donor_id', 'deleted_at'],
        postgresql_where=sa.text('deleted_at IS NULL')
    )
    
    # Extend donations table with family_member_id (Requirement 14.3)
    op.add_column(
        'donations',
        sa.Column('family_member_id', sa.String(36), nullable=True)
    )
    
    op.create_foreign_key(
        'fk_donations_family_member_id',
        'donations', 'family_members',
        ['family_member_id'], ['id'],
        ondelete='SET NULL'
    )
    
    op.create_index(
        'idx_donations_family_member_id',
        'donations',
        ['family_member_id']
    )
    
    # Extend dasha_recommendations table with family_member_id (Requirement 14.4)
    op.add_column(
        'dasha_recommendations',
        sa.Column('family_member_id', sa.String(36), nullable=True)
    )
    
    op.create_foreign_key(
        'fk_dasha_recommendations_family_member_id',
        'dasha_recommendations', 'family_members',
        ['family_member_id'], ['id'],
        ondelete='CASCADE'
    )
    
    op.create_index(
        'idx_dasha_recommendations_family_member_id',
        'dasha_recommendations',
        ['family_member_id']
    )


def downgrade():
    """Remove family_members table and related extensions"""
    
    # Drop indexes and foreign keys from dasha_recommendations
    op.drop_index('idx_dasha_recommendations_family_member_id')
    op.drop_constraint('fk_dasha_recommendations_family_member_id', 'dasha_recommendations', type_='foreignkey')
    op.drop_column('dasha_recommendations', 'family_member_id')
    
    # Drop indexes and foreign keys from donations
    op.drop_index('idx_donations_family_member_id')
    op.drop_constraint('fk_donations_family_member_id', 'donations', type_='foreignkey')
    op.drop_column('donations', 'family_member_id')
    
    # Drop family_members table indexes and constraints
    op.drop_index('idx_family_members_donor_active')
    op.drop_index('idx_family_members_deleted_at')
    op.drop_index('idx_family_members_donor_id')
    op.drop_constraint('fk_family_members_donor_id', 'family_members', type_='foreignkey')
    
    # Drop family_members table
    op.drop_table('family_members')
    
    # Drop relationship_type enum
    op.execute('DROP TYPE IF EXISTS relationshiptype')
