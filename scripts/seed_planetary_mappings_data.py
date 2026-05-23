#!/usr/bin/env python3
"""Seed planetary_remedy_mappings table with all 9 Navagraha planets"""
import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import uuid
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def seed():
    db = SessionLocal()

    # Check if data already exists
    result = db.execute(text("SELECT COUNT(*) FROM planetary_remedy_mappings"))
    count = result.scalar()
    if count > 0:
        print(f"planetary_remedy_mappings already has {count} rows. Skipping.")
        db.close()
        return

    now = datetime.utcnow()

    planets = [
        {
            "planet": "Sun",
            "associated_causes": ["Education", "Leadership Development"],
            "remedy_items": [
                {"name": "Wheat", "quantity": 5, "unit": "kg", "base_price_inr": 100},
                {"name": "Copper Items", "quantity": 1, "unit": "item", "base_price_inr": 500},
                {"name": "School Bags", "quantity": 1, "unit": "piece", "base_price_inr": 400},
                {"name": "Stationery Set", "quantity": 1, "unit": "set", "base_price_inr": 300},
                {"name": "Heaters for Winter in Schools", "quantity": 1, "unit": "item", "base_price_inr": 2000},
                {"name": "Roof Repair Materials for Schools", "quantity": 1, "unit": "set", "base_price_inr": 5000},
            ],
            "description": "Sun (Surya) represents authority, leadership, and vitality. Donations support education and leadership causes.",
        },
        {
            "planet": "Moon",
            "associated_causes": ["Healthcare", "Women Empowerment", "Child Welfare"],
            "remedy_items": [
                {"name": "White Rice", "quantity": 5, "unit": "kg", "base_price_inr": 200},
                {"name": "Milk Products", "quantity": 2, "unit": "kg", "base_price_inr": 300},
                {"name": "Silver Items", "quantity": 1, "unit": "item", "base_price_inr": 1000},
                {"name": "Winter Clothing for Children", "quantity": 1, "unit": "set", "base_price_inr": 800},
                {"name": "Cerelac/Child Nutrition", "quantity": 2, "unit": "kg", "base_price_inr": 400},
                {"name": "New Mother Health Nutrition", "quantity": 1, "unit": "package", "base_price_inr": 600},
                {"name": "Women Sanitary Pads", "quantity": 10, "unit": "packs", "base_price_inr": 500},
            ],
            "description": "Moon (Chandra) represents emotions, mind, and nurturing. Donations support healthcare for children and women causes.",
        },
        {
            "planet": "Mars",
            "associated_causes": ["Disaster Relief", "Emergency Services"],
            "remedy_items": [
                {"name": "Red Lentils (Masoor Dal)", "quantity": 5, "unit": "kg", "base_price_inr": 150},
                {"name": "Jaggery (Gur)", "quantity": 2, "unit": "kg", "base_price_inr": 120},
                {"name": "Red Clothes/Jackets", "quantity": 1, "unit": "piece", "base_price_inr": 600},
                {"name": "Red Blankets", "quantity": 1, "unit": "piece", "base_price_inr": 500},
            ],
            "description": "Mars (Mangal) represents energy, courage, and action. Donations support emergency and disaster relief.",
        },
        {
            "planet": "Mercury",
            "associated_causes": ["Education", "Communication"],
            "remedy_items": [
                {"name": "Green Gram (Moong Dal)", "quantity": 5, "unit": "kg", "base_price_inr": 180},
                {"name": "Emerald (or equivalent donation)", "quantity": 1, "unit": "item", "base_price_inr": 3000},
                {"name": "Green Blankets", "quantity": 1, "unit": "piece", "base_price_inr": 500},
                {"name": "Food at Temple Langar", "quantity": 1, "unit": "meal service", "base_price_inr": 1000},
                {"name": "Food at Community Centers", "quantity": 1, "unit": "meal service", "base_price_inr": 1000},
            ],
            "description": "Mercury (Budh) represents intellect, communication, and learning. Donations support education and communication causes.",
        },
        {
            "planet": "Jupiter",
            "associated_causes": ["Education", "Child Welfare", "Religious"],
            "remedy_items": [
                {"name": "Yellow Channa Dal (Bengal Gram)", "quantity": 5, "unit": "kg", "base_price_inr": 120},
                {"name": "Turmeric (Haldi)", "quantity": 1, "unit": "kg", "base_price_inr": 300},
                {"name": "Gold (or equivalent donation)", "quantity": 1, "unit": "item", "base_price_inr": 5000},
            ],
            "description": "Jupiter (Guru) represents wisdom, knowledge, and spirituality. Donations support education, child welfare, and religious causes.",
        },
        {
            "planet": "Venus",
            "associated_causes": ["Arts and Culture", "Women Empowerment"],
            "remedy_items": [
                {"name": "White Items", "quantity": 1, "unit": "set", "base_price_inr": 400},
                {"name": "Sugar", "quantity": 2, "unit": "kg", "base_price_inr": 100},
                {"name": "Diamond (or equivalent donation)", "quantity": 1, "unit": "item", "base_price_inr": 10000},
            ],
            "description": "Venus (Shukra) represents beauty, arts, and luxury. Donations support arts, culture, and women empowerment causes.",
        },
        {
            "planet": "Saturn",
            "associated_causes": ["Labor Welfare", "Elderly Care"],
            "remedy_items": [
                {"name": "Black Gram (Urad Dal)", "quantity": 5, "unit": "kg", "base_price_inr": 160},
                {"name": "Iron Items", "quantity": 1, "unit": "item", "base_price_inr": 300},
                {"name": "Hospital Treatment for Elderly", "quantity": 1, "unit": "service", "base_price_inr": 5000},
                {"name": "Dentures for Elderly", "quantity": 1, "unit": "set", "base_price_inr": 3000},
                {"name": "Walking Sticks", "quantity": 1, "unit": "piece", "base_price_inr": 500},
            ],
            "description": "Saturn (Shani) represents discipline, hard work, and service. Donations support labor welfare and elderly care.",
        },
        {
            "planet": "Rahu",
            "associated_causes": ["Technology", "Innovation", "Infrastructure"],
            "remedy_items": [
                {"name": "Blue/Black Items", "quantity": 1, "unit": "set", "base_price_inr": 400},
                {"name": "Road Construction/Repair Donation", "quantity": 1, "unit": "service", "base_price_inr": 10000},
                {"name": "Eye Surgery for Poor and Elderly", "quantity": 1, "unit": "surgery", "base_price_inr": 15000},
            ],
            "description": "Rahu represents innovation, technology, and unconventional paths. Donations support technology and infrastructure.",
        },
        {
            "planet": "Ketu",
            "associated_causes": ["Spiritual Development", "Disability Support"],
            "remedy_items": [
                {"name": "Multi-colored Items", "quantity": 1, "unit": "set", "base_price_inr": 400},
                {"name": "Wheelchair for Disabled", "quantity": 1, "unit": "piece", "base_price_inr": 8000},
                {"name": "Crutches", "quantity": 1, "unit": "pair", "base_price_inr": 1000},
                {"name": "Walking Sticks for Disabled", "quantity": 1, "unit": "piece", "base_price_inr": 500},
            ],
            "description": "Ketu represents spirituality, detachment, and liberation. Donations support spiritual causes and disability support.",
        },
    ]

    import json

    for p in planets:
        db.execute(
            text("""
                INSERT INTO planetary_remedy_mappings (id, planet, associated_causes, remedy_items, description, created_at, updated_at)
                VALUES (:id, :planet, :causes, :items, :desc, :now, :now)
            """),
            {
                "id": str(uuid.uuid4()),
                "planet": p["planet"],
                "causes": json.dumps(p["associated_causes"]),
                "items": json.dumps(p["remedy_items"]),
                "desc": p["description"],
                "now": now,
            },
        )

    db.commit()
    print(f"Seeded {len(planets)} planetary remedy mappings")

    # Verify
    result = db.execute(text("SELECT planet, associated_causes FROM planetary_remedy_mappings ORDER BY planet"))
    for row in result:
        print(f"  {row[0]}: {row[1]}")

    db.close()


if __name__ == "__main__":
    seed()
