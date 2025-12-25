"""Seed data for states, cities, and cause categories

Revision ID: 002
Revises: 001
Create Date: 2024-12-09 10:20:00

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Insert seed data for states, cities, and cause categories"""
    
    # Create reference tables for states, cities, and causes
    op.create_table(
        'states',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(100), nullable=False, unique=True),
        sa.Column('code', sa.String(10), nullable=False, unique=True),
    )
    
    op.create_table(
        'cities',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('state_code', sa.String(10), nullable=False),
    )
    op.create_index('ix_cities_state_code', 'cities', ['state_code'])
    
    op.create_table(
        'cause_categories',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(100), nullable=False, unique=True),
        sa.Column('description', sa.String(500)),
    )
    
    # Insert Indian states
    states_data = [
        ('Andhra Pradesh', 'AP'),
        ('Arunachal Pradesh', 'AR'),
        ('Assam', 'AS'),
        ('Bihar', 'BR'),
        ('Chhattisgarh', 'CG'),
        ('Goa', 'GA'),
        ('Gujarat', 'GJ'),
        ('Haryana', 'HR'),
        ('Himachal Pradesh', 'HP'),
        ('Jharkhand', 'JH'),
        ('Karnataka', 'KA'),
        ('Kerala', 'KL'),
        ('Madhya Pradesh', 'MP'),
        ('Maharashtra', 'MH'),
        ('Manipur', 'MN'),
        ('Meghalaya', 'ML'),
        ('Mizoram', 'MZ'),
        ('Nagaland', 'NL'),
        ('Odisha', 'OR'),
        ('Punjab', 'PB'),
        ('Rajasthan', 'RJ'),
        ('Sikkim', 'SK'),
        ('Tamil Nadu', 'TN'),
        ('Telangana', 'TG'),
        ('Tripura', 'TR'),
        ('Uttar Pradesh', 'UP'),
        ('Uttarakhand', 'UK'),
        ('West Bengal', 'WB'),
        ('Andaman and Nicobar Islands', 'AN'),
        ('Chandigarh', 'CH'),
        ('Dadra and Nagar Haveli and Daman and Diu', 'DH'),
        ('Delhi', 'DL'),
        ('Jammu and Kashmir', 'JK'),
        ('Ladakh', 'LA'),
        ('Lakshadweep', 'LD'),
        ('Puducherry', 'PY'),
    ]
    
    op.bulk_insert(
        sa.table('states',
                 sa.column('name', sa.String),
                 sa.column('code', sa.String)),
        [{'name': name, 'code': code} for name, code in states_data]
    )
    
    # Insert major cities
    cities_data = [
        # Maharashtra
        ('Mumbai', 'MH'), ('Pune', 'MH'), ('Nagpur', 'MH'), ('Nashik', 'MH'),
        # Delhi
        ('New Delhi', 'DL'), ('Delhi', 'DL'),
        # Karnataka
        ('Bangalore', 'KA'), ('Mysore', 'KA'), ('Mangalore', 'KA'),
        # Tamil Nadu
        ('Chennai', 'TN'), ('Coimbatore', 'TN'), ('Madurai', 'TN'),
        # Telangana
        ('Hyderabad', 'TG'), ('Warangal', 'TG'),
        # Gujarat
        ('Ahmedabad', 'GJ'), ('Surat', 'GJ'), ('Vadodara', 'GJ'),
        # West Bengal
        ('Kolkata', 'WB'), ('Howrah', 'WB'),
        # Rajasthan
        ('Jaipur', 'RJ'), ('Jodhpur', 'RJ'), ('Udaipur', 'RJ'),
        # Uttar Pradesh
        ('Lucknow', 'UP'), ('Kanpur', 'UP'), ('Agra', 'UP'), ('Varanasi', 'UP'),
        # Punjab
        ('Chandigarh', 'PB'), ('Ludhiana', 'PB'), ('Amritsar', 'PB'),
        # Kerala
        ('Thiruvananthapuram', 'KL'), ('Kochi', 'KL'), ('Kozhikode', 'KL'),
        # Madhya Pradesh
        ('Bhopal', 'MP'), ('Indore', 'MP'),
        # Bihar
        ('Patna', 'BR'), ('Gaya', 'BR'),
        # Haryana
        ('Gurgaon', 'HR'), ('Faridabad', 'HR'),
        # Andhra Pradesh
        ('Visakhapatnam', 'AP'), ('Vijayawada', 'AP'),
    ]
    
    op.bulk_insert(
        sa.table('cities',
                 sa.column('name', sa.String),
                 sa.column('state_code', sa.String)),
        [{'name': name, 'state_code': code} for name, code in cities_data]
    )
    
    # Insert cause categories
    causes_data = [
        ('Education', 'Supporting educational initiatives, schools, scholarships, and literacy programs'),
        ('Healthcare', 'Medical care, hospitals, health camps, disease prevention, and wellness programs'),
        ('Poverty Alleviation', 'Programs to reduce poverty, provide basic necessities, and economic empowerment'),
        ('Child Welfare', 'Child protection, orphanages, child education, and development programs'),
        ('Women Empowerment', 'Women\'s rights, skill development, safety, and economic independence'),
        ('Environment', 'Environmental conservation, tree plantation, wildlife protection, and sustainability'),
        ('Animal Welfare', 'Animal rescue, shelters, veterinary care, and wildlife conservation'),
        ('Disaster Relief', 'Emergency response, rehabilitation, and disaster preparedness'),
        ('Rural Development', 'Infrastructure, agriculture, water supply, and rural community development'),
        ('Elderly Care', 'Old age homes, healthcare for elderly, and senior citizen welfare'),
        ('Disability Support', 'Support for persons with disabilities, accessibility, and inclusive programs'),
        ('Arts and Culture', 'Preservation of cultural heritage, arts promotion, and cultural education'),
        ('Sports Development', 'Sports training, infrastructure, and athlete support programs'),
        ('Skill Development', 'Vocational training, employment programs, and skill enhancement'),
        ('Food Security', 'Hunger relief, food distribution, and nutrition programs'),
        ('Water and Sanitation', 'Clean water access, sanitation facilities, and hygiene programs'),
        ('Legal Aid', 'Free legal services, rights awareness, and justice access'),
        ('Mental Health', 'Mental health awareness, counseling, and psychological support'),
        ('Tribal Welfare', 'Support for tribal communities, rights protection, and development'),
        ('Urban Development', 'Slum development, urban housing, and city infrastructure'),
    ]
    
    op.bulk_insert(
        sa.table('cause_categories',
                 sa.column('name', sa.String),
                 sa.column('description', sa.String)),
        [{'name': name, 'description': desc} for name, desc in causes_data]
    )


def downgrade() -> None:
    """Remove seed data and reference tables"""
    op.drop_table('cause_categories')
    op.drop_table('cities')
    op.drop_table('states')
