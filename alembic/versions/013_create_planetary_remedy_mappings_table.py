"""Create planetary_remedy_mappings table with seed data

Revision ID: 013
Revises: 012
Create Date: 2025-12-22 20:10:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSON
from datetime import datetime
import uuid


# revision identifiers, used by Alembic.
revision = '013'
down_revision = '012'
branch_labels = None
depends_on = None


def upgrade():
    """Create planetary_remedy_mappings table and seed with data for all 9 planets"""
    # Create table
    op.create_table(
        'planetary_remedy_mappings',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('planet', sa.String(50), nullable=False, unique=True),
        sa.Column('associated_causes', JSON, nullable=False),
        sa.Column('remedy_items', JSON, nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )
    
    # Seed data for all 9 planets (Navagraha)
    now = datetime.utcnow()
    
    planetary_data = [
        {
            'id': str(uuid.uuid4()),
            'planet': 'Sun',
            'associated_causes': ['Education', 'Leadership Development'],
            'remedy_items': [
                {'name': 'Wheat', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 100},
                {'name': 'Copper Items', 'quantity': 1, 'unit': 'item', 'base_price_inr': 500},
                {'name': 'School Bags', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 400},
                {'name': 'Stationery Set', 'quantity': 1, 'unit': 'set', 'base_price_inr': 300},
                {'name': 'Heaters for Winter in Schools', 'quantity': 1, 'unit': 'item', 'base_price_inr': 2000},
                {'name': 'Roof Repair Materials for Schools', 'quantity': 1, 'unit': 'set', 'base_price_inr': 5000}
            ],
            'description': 'Sun (Surya) represents authority, leadership, and vitality. Donations support education and leadership causes.',
            'created_at': now,
            'updated_at': now
        },
        {
            'id': str(uuid.uuid4()),
            'planet': 'Moon',
            'associated_causes': ['Healthcare', 'Women Empowerment', 'Child Welfare'],
            'remedy_items': [
                {'name': 'White Rice', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 200},
                {'name': 'Milk Products', 'quantity': 2, 'unit': 'kg', 'base_price_inr': 300},
                {'name': 'Silver Items', 'quantity': 1, 'unit': 'item', 'base_price_inr': 1000},
                {'name': 'Winter Clothing for Children', 'quantity': 1, 'unit': 'set', 'base_price_inr': 800},
                {'name': 'Cerelac/Child Nutrition', 'quantity': 2, 'unit': 'kg', 'base_price_inr': 400},
                {'name': 'New Mother Health Nutrition', 'quantity': 1, 'unit': 'package', 'base_price_inr': 600},
                {'name': 'Women Sanitary Pads', 'quantity': 10, 'unit': 'packs', 'base_price_inr': 500}
            ],
            'description': 'Moon (Chandra) represents emotions, mind, and nurturing. Donations support healthcare for children and women causes including nutrition and sanitary products.',
            'created_at': now,
            'updated_at': now
        },
        {
            'id': str(uuid.uuid4()),
            'planet': 'Mars',
            'associated_causes': ['Disaster Relief', 'Emergency Services'],
            'remedy_items': [
                {'name': 'Red Lentils (Masoor Dal)', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 150},
                {'name': 'Jaggery (Gur)', 'quantity': 2, 'unit': 'kg', 'base_price_inr': 120},
                {'name': 'Red Clothes/Jackets', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 600},
                {'name': 'Red Blankets', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 500}
            ],
            'description': 'Mars (Mangal) represents energy, courage, and action. Donations support emergency and disaster relief with red clothing items.',
            'created_at': now,
            'updated_at': now
        },
        {
            'id': str(uuid.uuid4()),
            'planet': 'Mercury',
            'associated_causes': ['Education', 'Communication'],
            'remedy_items': [
                {'name': 'Green Gram (Moong Dal)', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 180},
                {'name': 'Emerald (or equivalent donation)', 'quantity': 1, 'unit': 'item', 'base_price_inr': 3000},
                {'name': 'Green Blankets', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 500},
                {'name': 'Food at Temple Langar', 'quantity': 1, 'unit': 'meal service', 'base_price_inr': 1000},
                {'name': 'Food at Community Centers', 'quantity': 1, 'unit': 'meal service', 'base_price_inr': 1000}
            ],
            'description': 'Mercury (Budh) represents intellect, communication, and learning. Donations support education and communication causes including community food services.',
            'created_at': now,
            'updated_at': now
        },
        {
            'id': str(uuid.uuid4()),
            'planet': 'Jupiter',
            'associated_causes': ['Education', 'Child Welfare', 'Religious'],
            'remedy_items': [
                {'name': 'Yellow Channa Dal (Bengal Gram)', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 120},
                {'name': 'Turmeric (Haldi)', 'quantity': 1, 'unit': 'kg', 'base_price_inr': 300},
                {'name': 'Gold (or equivalent donation)', 'quantity': 1, 'unit': 'item', 'base_price_inr': 5000}
            ],
            'description': 'Jupiter (Brihaspati/Guru) represents wisdom, knowledge, and spirituality. Donations support education, child welfare, and religious causes.',
            'created_at': now,
            'updated_at': now
        },
        {
            'id': str(uuid.uuid4()),
            'planet': 'Venus',
            'associated_causes': ['Arts and Culture', 'Women Empowerment'],
            'remedy_items': [
                {'name': 'White Items', 'quantity': 1, 'unit': 'set', 'base_price_inr': 400},
                {'name': 'Sugar', 'quantity': 2, 'unit': 'kg', 'base_price_inr': 100},
                {'name': 'Diamond (or equivalent donation)', 'quantity': 1, 'unit': 'item', 'base_price_inr': 10000}
            ],
            'description': 'Venus (Shukra) represents beauty, arts, and luxury. Donations support arts, culture, and women empowerment causes.',
            'created_at': now,
            'updated_at': now
        },
        {
            'id': str(uuid.uuid4()),
            'planet': 'Saturn',
            'associated_causes': ['Labor Welfare', 'Elderly Care'],
            'remedy_items': [
                {'name': 'Black Gram (Urad Dal)', 'quantity': 5, 'unit': 'kg', 'base_price_inr': 160},
                {'name': 'Iron Items', 'quantity': 1, 'unit': 'item', 'base_price_inr': 300},
                {'name': 'Hospital Treatment for Elderly', 'quantity': 1, 'unit': 'service', 'base_price_inr': 5000},
                {'name': 'Dentures for Elderly', 'quantity': 1, 'unit': 'set', 'base_price_inr': 3000},
                {'name': 'Walking Sticks', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 500}
            ],
            'description': 'Saturn (Shani) represents discipline, hard work, and service. Donations support labor welfare and elderly care including medical treatment and mobility aids.',
            'created_at': now,
            'updated_at': now
        },
        {
            'id': str(uuid.uuid4()),
            'planet': 'Rahu',
            'associated_causes': ['Technology', 'Innovation', 'Infrastructure'],
            'remedy_items': [
                {'name': 'Blue/Black Items', 'quantity': 1, 'unit': 'set', 'base_price_inr': 400},
                {'name': 'Road Construction/Repair Donation', 'quantity': 1, 'unit': 'service', 'base_price_inr': 10000},
                {'name': 'Eye Surgery for Poor and Elderly', 'quantity': 1, 'unit': 'surgery', 'base_price_inr': 15000}
            ],
            'description': 'Rahu represents innovation, technology, and unconventional paths. Donations support technology, road infrastructure, and eye surgery for the poor and elderly.',
            'created_at': now,
            'updated_at': now
        },
        {
            'id': str(uuid.uuid4()),
            'planet': 'Ketu',
            'associated_causes': ['Spiritual Development', 'Disability Support'],
            'remedy_items': [
                {'name': 'Multi-colored Items', 'quantity': 1, 'unit': 'set', 'base_price_inr': 400},
                {'name': 'Wheelchair for Disabled', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 8000},
                {'name': 'Crutches', 'quantity': 1, 'unit': 'pair', 'base_price_inr': 1000},
                {'name': 'Walking Sticks for Disabled', 'quantity': 1, 'unit': 'piece', 'base_price_inr': 500}
            ],
            'description': 'Ketu represents spirituality, detachment, and liberation. Donations support spiritual causes and help disabled people with mobility aids.',
            'created_at': now,
            'updated_at': now
        }
    ]
    
    # Insert seed data
    op.bulk_insert(
        sa.table('planetary_remedy_mappings',
                 sa.column('id', sa.String),
                 sa.column('planet', sa.String),
                 sa.column('associated_causes', JSON),
                 sa.column('remedy_items', JSON),
                 sa.column('description', sa.Text),
                 sa.column('created_at', sa.DateTime),
                 sa.column('updated_at', sa.DateTime)),
        planetary_data
    )


def downgrade():
    """Drop planetary_remedy_mappings table"""
    op.drop_table('planetary_remedy_mappings')
