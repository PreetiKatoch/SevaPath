#!/usr/bin/env python3
"""
Seed data script for admin portal implementation
Creates:
- Admin user (username: Sevapath, password: Vinay123#)
- NGO causes (10-15 predefined causes)
- Remedies (50-80 remedies across 9 planets)

Usage:
    python scripts/seed_admin_data.py
    OR in Docker:
    docker compose exec backend python scripts/seed_admin_data.py
"""
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import bcrypt
import uuid
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.config import settings

# Database connection
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def generate_uuid() -> str:
    """Generate UUID as string (VARCHAR(36))"""
    return str(uuid.uuid4())


def hash_password(password: str) -> str:
    """Hash password using bcrypt with cost factor 12"""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def seed_admin_user(session):
    """Create admin user: Sevapath / Vinay123#"""
    print("Seeding admin user...")
    
    # Check if admin already exists
    result = session.execute(
        text("SELECT id FROM admin_users WHERE username = :username"),
        {"username": "Sevapath"}
    )
    existing = result.fetchone()
    
    if existing:
        print("  ✓ Admin user 'Sevapath' already exists")
        return existing[0]
    
    # Create admin user
    admin_id = generate_uuid()
    password_hash = hash_password("Vinay123#")
    
    session.execute(
        text("""
            INSERT INTO admin_users (id, username, password_hash, email, role, is_active, created_at, updated_at)
            VALUES (:id, :username, :password_hash, :email, :role, :is_active, :created_at, :updated_at)
        """),
        {
            "id": admin_id,
            "username": "Sevapath",
            "password_hash": password_hash,
            "email": "admin@sevapath.com",
            "role": "super_admin",
            "is_active": True,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
    )
    
    print(f"  ✓ Created admin user 'Sevapath' (ID: {admin_id})")
    return admin_id


def seed_ngo_causes(session):
    """Seed 10-15 NGO causes for dropdown"""
    print("\nSeeding NGO causes...")
    
    causes_data = [
        ("Women_Empowerment", "Women Empowerment", "Skill development, education, and economic empowerment for women", 1),
        ("Children_Education", "Children Education", "Education support and learning resources for underprivileged children", 2),
        ("Elderly_Care", "Elderly Care", "Support and care services for senior citizens", 3),
        ("Food_Security", "Food Security", "Providing meals and nutrition to those in need", 4),
        ("Healthcare", "Healthcare", "Medical care, health camps, and wellness programs", 5),
        ("Animal_Welfare", "Animal Welfare", "Animal rescue, shelters, and veterinary care", 6),
        ("Environment", "Environment Conservation", "Tree plantation, wildlife protection, and sustainability", 7),
        ("Disability_Support", "Disability Support", "Support for persons with disabilities and inclusive programs", 8),
        ("Poverty_Alleviation", "Poverty Alleviation", "Programs to reduce poverty and provide basic necessities", 9),
        ("Rural_Development", "Rural Development", "Infrastructure and community development in rural areas", 10),
        ("Disaster_Relief", "Disaster Relief", "Emergency response and rehabilitation", 11),
        ("Skill_Development", "Skill Development", "Vocational training and employment programs", 12),
    ]
    
    inserted_count = 0
    for cause_code, display_name, description, display_order in causes_data:
        # Check if cause already exists
        result = session.execute(
            text("SELECT id FROM ngo_causes WHERE cause_code = :cause_code"),
            {"cause_code": cause_code}
        )
        existing = result.fetchone()
        
        if existing:
            continue
        
        # Insert cause
        cause_id = generate_uuid()
        session.execute(
            text("""
                INSERT INTO ngo_causes (id, cause_code, display_name, description, is_active, display_order, created_at)
                VALUES (:id, :cause_code, :display_name, :description, :is_active, :display_order, :created_at)
            """),
            {
                "id": cause_id,
                "cause_code": cause_code,
                "display_name": display_name,
                "description": description,
                "is_active": True,
                "display_order": display_order,
                "created_at": datetime.now()
            }
        )
        inserted_count += 1
    
    print(f"  ✓ Inserted {inserted_count} NGO causes")


def seed_remedies(session, admin_id: str):
    """Seed 50-80 remedies across 9 planets"""
    print("\nSeeding remedies...")
    
    # Remedies data: (planet, item, quantity, unit, recipient_type, base_price_inr, priority)
    remedies_data = [
        # Sun (5-8 remedies)
        ("Sun", "Wheat", "5", "kg", "poor", 150, 1),
        ("Sun", "Jaggery", "2", "kg", "poor", 120, 2),
        ("Sun", "Red Cloth", "2", "meters", "poor", 200, 3),
        ("Sun", "Copper Vessel", "1", "piece", "temple", 500, 4),
        ("Sun", "Red Lentils", "2", "kg", "poor", 180, 5),
        ("Sun", "Saffron", "5", "grams", "temple", 800, 6),
        
        # Moon (6-9 remedies)
        ("Moon", "White Rice", "10", "kg", "poor", 400, 1),
        ("Moon", "Milk", "5", "liters", "children", 250, 2),
        ("Moon", "White Cloth", "3", "meters", "women", 300, 3),
        ("Moon", "Silver Coin", "1", "piece", "temple", 1000, 4),
        ("Moon", "Curd", "2", "kg", "poor", 100, 5),
        ("Moon", "White Flowers", "1", "bunch", "temple", 150, 6),
        ("Moon", "Pearl", "1", "piece", "temple", 2000, 7),
        
        # Mars (5-8 remedies)
        ("Mars", "Red Lentils", "3", "kg", "poor", 270, 1),
        ("Mars", "Jaggery", "2", "kg", "poor", 120, 2),
        ("Mars", "Red Cloth", "2", "meters", "poor", 200, 3),
        ("Mars", "Copper Utensils", "1", "set", "poor", 600, 4),
        ("Mars", "Wheat Bread", "20", "pieces", "poor", 100, 5),
        ("Mars", "Red Coral", "1", "piece", "temple", 3000, 6),
        
        # Mercury (6-9 remedies)
        ("Mercury", "Green Moong Dal", "3", "kg", "poor", 300, 1),
        ("Mercury", "Green Cloth", "2", "meters", "poor", 250, 2),
        ("Mercury", "Books", "5", "pieces", "students", 500, 3),
        ("Mercury", "Emerald", "1", "piece", "temple", 5000, 4),
        ("Mercury", "Green Vegetables", "5", "kg", "poor", 200, 5),
        ("Mercury", "Spinach", "3", "kg", "poor", 150, 6),
        ("Mercury", "Brass Utensils", "1", "set", "poor", 800, 7),
        
        # Jupiter (7-10 remedies)
        ("Jupiter", "Channa Dal", "5", "kg", "children", 400, 1),
        ("Jupiter", "Yellow Cloth", "2", "meters", "poor", 250, 2),
        ("Jupiter", "Turmeric", "500", "grams", "poor", 100, 3),
        ("Jupiter", "Yellow Sapphire", "1", "piece", "temple", 10000, 4),
        ("Jupiter", "Saffron", "5", "grams", "temple", 800, 5),
        ("Jupiter", "Gold Coin", "1", "piece", "temple", 5000, 6),
        ("Jupiter", "Books for Education", "10", "pieces", "students", 1000, 7),
        ("Jupiter", "Yellow Flowers", "1", "bunch", "temple", 150, 8),
        
        # Venus (6-9 remedies)
        ("Venus", "White Rice", "5", "kg", "women", 200, 1),
        ("Venus", "White Cloth", "3", "meters", "women", 300, 2),
        ("Venus", "Sugar", "2", "kg", "poor", 100, 3),
        ("Venus", "Diamond", "1", "piece", "temple", 50000, 4),
        ("Venus", "White Flowers", "2", "bunches", "temple", 300, 5),
        ("Venus", "Ghee", "1", "liter", "temple", 600, 6),
        ("Venus", "Silver Ornaments", "1", "piece", "women", 2000, 7),
        
        # Saturn (7-10 remedies)
        ("Saturn", "Black Sesame", "1", "kg", "poor", 150, 1),
        ("Saturn", "Black Cloth", "2", "meters", "poor", 200, 2),
        ("Saturn", "Mustard Oil", "2", "liters", "poor", 250, 3),
        ("Saturn", "Iron Utensils", "1", "set", "poor", 400, 4),
        ("Saturn", "Black Gram", "3", "kg", "poor", 180, 5),
        ("Saturn", "Blue Sapphire", "1", "piece", "temple", 15000, 6),
        ("Saturn", "Black Blanket", "1", "piece", "poor", 500, 7),
        ("Saturn", "Leather Shoes", "1", "pair", "poor", 300, 8),
        
        # Rahu (5-8 remedies)
        ("Rahu", "Black Gram", "3", "kg", "poor", 180, 1),
        ("Rahu", "Mustard Oil", "2", "liters", "poor", 250, 2),
        ("Rahu", "Blue Cloth", "2", "meters", "poor", 250, 3),
        ("Rahu", "Hessonite Garnet", "1", "piece", "temple", 8000, 4),
        ("Rahu", "Coconut", "11", "pieces", "temple", 200, 5),
        ("Rahu", "Blanket", "1", "piece", "poor", 400, 6),
        
        # Ketu (5-8 remedies)
        ("Ketu", "Black Sesame", "1", "kg", "poor", 150, 1),
        ("Ketu", "Blanket", "1", "piece", "poor", 400, 2),
        ("Ketu", "Cat's Eye", "1", "piece", "temple", 12000, 3),
        ("Ketu", "Kusha Grass", "1", "bundle", "temple", 100, 4),
        ("Ketu", "Incense Sticks", "100", "pieces", "temple", 150, 5),
        ("Ketu", "Spiritual Books", "5", "pieces", "temple", 500, 6),
    ]
    
    inserted_count = 0
    for planet, item, quantity, unit, recipient_type, base_price_inr, priority in remedies_data:
        # Check if remedy already exists
        result = session.execute(
            text("""
                SELECT id FROM remedies 
                WHERE planet = :planet AND item = :item AND quantity = :quantity AND unit = :unit
            """),
            {"planet": planet, "item": item, "quantity": quantity, "unit": unit}
        )
        existing = result.fetchone()
        
        if existing:
            continue
        
        # Insert remedy
        remedy_id = generate_uuid()
        session.execute(
            text("""
                INSERT INTO remedies (
                    id, planet, item, quantity, unit, recipient_type, 
                    base_price_inr, priority, is_active, created_by, created_at, updated_at
                )
                VALUES (
                    :id, :planet, :item, :quantity, :unit, :recipient_type,
                    :base_price_inr, :priority, :is_active, :created_by, :created_at, :updated_at
                )
            """),
            {
                "id": remedy_id,
                "planet": planet,
                "item": item,
                "quantity": quantity,
                "unit": unit,
                "recipient_type": recipient_type,
                "base_price_inr": base_price_inr,
                "priority": priority,
                "is_active": True,
                "created_by": admin_id,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
        )
        inserted_count += 1
    
    print(f"  ✓ Inserted {inserted_count} remedies")
    
    # Print summary by planet
    result = session.execute(
        text("SELECT planet, COUNT(*) as count FROM remedies GROUP BY planet ORDER BY planet")
    )
    print("\n  Remedies by planet:")
    for row in result:
        print(f"    {row[0]}: {row[1]} remedies")


def verify_data(session):
    """Verify seeded data"""
    print("\n" + "="*60)
    print("VERIFICATION")
    print("="*60)
    
    # Check admin user
    result = session.execute(text("SELECT COUNT(*) FROM admin_users"))
    admin_count = result.scalar()
    print(f"✓ Admin users: {admin_count}")
    
    # Check causes
    result = session.execute(text("SELECT COUNT(*) FROM ngo_causes WHERE is_active = true"))
    causes_count = result.scalar()
    print(f"✓ Active NGO causes: {causes_count}")
    
    # Check remedies
    result = session.execute(text("SELECT COUNT(*) FROM remedies WHERE is_active = true"))
    remedies_count = result.scalar()
    print(f"✓ Active remedies: {remedies_count}")
    
    # Check admin user details
    result = session.execute(
        text("SELECT username, email, role FROM admin_users WHERE username = 'Sevapath'")
    )
    admin = result.fetchone()
    if admin:
        print(f"\nAdmin User Details:")
        print(f"  Username: {admin[0]}")
        print(f"  Email: {admin[1]}")
        print(f"  Role: {admin[2]}")
        print(f"  Password: Vinay123# (bcrypt hashed)")


def main():
    """Main execution"""
    print("="*60)
    print("ADMIN PORTAL SEED DATA SCRIPT")
    print("="*60)
    print(f"Database: {settings.database_url.split('@')[-1]}")  # Hide credentials
    print("="*60)
    
    session = SessionLocal()
    
    try:
        # Seed data
        admin_id = seed_admin_user(session)
        seed_ngo_causes(session)
        seed_remedies(session, admin_id)
        
        # Commit all changes
        session.commit()
        print("\n✓ All changes committed successfully")
        
        # Verify
        verify_data(session)
        
        print("\n" + "="*60)
        print("SEED DATA SCRIPT COMPLETED SUCCESSFULLY")
        print("="*60)
        
    except Exception as e:
        session.rollback()
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        session.close()


if __name__ == "__main__":
    main()
