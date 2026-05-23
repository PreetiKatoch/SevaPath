#!/usr/bin/env python3
"""
Seed 13 test NGOs (NGO05 to NGO17) with different cities and causes.
All created with status=pending for admin to approve manually.
Password: Vinay123#

Usage:
    finch cp scripts/seed_test_ngos.py ngo-backend:/app/seed_test_ngos.py
    finch exec ngo-backend python /app/seed_test_ngos.py
"""
import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import uuid
import json
import bcrypt
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def main():
    db = SessionLocal()
    password_hash = hash_password("Vinay123#")

    ngos = [
        {
            "name": "NGO05",
            "phone": "+919535620005",
            "email": "ngo05@test.com",
            "city": "Mumbai",
            "state": "Maharashtra",
            "causes": ["Women_Empowerment"],
            "pan": "ABCDE0005F",
            "reg_num": "REG-NGO05-2026",
        },
        {
            "name": "NGO06",
            "phone": "+919535620006",
            "email": "ngo06@test.com",
            "city": "Delhi",
            "state": "Delhi",
            "causes": ["Children_Education"],
            "pan": "ABCDE0006F",
            "reg_num": "REG-NGO06-2026",
        },
        {
            "name": "NGO07",
            "phone": "+919535620007",
            "email": "ngo07@test.com",
            "city": "Bangalore",
            "state": "Karnataka",
            "causes": ["Elderly_Care"],
            "pan": "ABCDE0007F",
            "reg_num": "REG-NGO07-2026",
        },
        {
            "name": "NGO08",
            "phone": "+919535620008",
            "email": "ngo08@test.com",
            "city": "Chennai",
            "state": "Tamil Nadu",
            "causes": ["Food_Security"],
            "pan": "ABCDE0008F",
            "reg_num": "REG-NGO08-2026",
        },
        {
            "name": "NGO09",
            "phone": "+919535620009",
            "email": "ngo09@test.com",
            "city": "Hyderabad",
            "state": "Telangana",
            "causes": ["Healthcare"],
            "pan": "ABCDE0009F",
            "reg_num": "REG-NGO09-2026",
        },
        {
            "name": "NGO10",
            "phone": "+919535620010",
            "email": "ngo10@test.com",
            "city": "Kolkata",
            "state": "West Bengal",
            "causes": ["Animal_Welfare"],
            "pan": "ABCDE0010F",
            "reg_num": "REG-NGO10-2026",
        },
        {
            "name": "NGO11",
            "phone": "+919535620011",
            "email": "ngo11@test.com",
            "city": "Pune",
            "state": "Maharashtra",
            "causes": ["Environment"],
            "pan": "ABCDE0011F",
            "reg_num": "REG-NGO11-2026",
        },
        {
            "name": "NGO12",
            "phone": "+919535620012",
            "email": "ngo12@test.com",
            "city": "Jaipur",
            "state": "Rajasthan",
            "causes": ["Disability_Support"],
            "pan": "ABCDE0012F",
            "reg_num": "REG-NGO12-2026",
        },
        {
            "name": "NGO13",
            "phone": "+919535620013",
            "email": "ngo13@test.com",
            "city": "Lucknow",
            "state": "Uttar Pradesh",
            "causes": ["Poverty_Alleviation"],
            "pan": "ABCDE0013F",
            "reg_num": "REG-NGO13-2026",
        },
        {
            "name": "NGO14",
            "phone": "+919535620014",
            "email": "ngo14@test.com",
            "city": "Ahmedabad",
            "state": "Gujarat",
            "causes": ["Rural_Development"],
            "pan": "ABCDE0014F",
            "reg_num": "REG-NGO14-2026",
        },
        {
            "name": "NGO15",
            "phone": "+919535620015",
            "email": "ngo15@test.com",
            "city": "Varanasi",
            "state": "Uttar Pradesh",
            "causes": ["Disaster_Relief"],
            "pan": "ABCDE0015F",
            "reg_num": "REG-NGO15-2026",
        },
        {
            "name": "NGO16",
            "phone": "+919535620016",
            "email": "ngo16@test.com",
            "city": "Chandigarh",
            "state": "Chandigarh",
            "causes": ["Skill_Development"],
            "pan": "ABCDE0016F",
            "reg_num": "REG-NGO16-2026",
        },
        {
            "name": "NGO17",
            "phone": "+919535620017",
            "email": "ngo17@test.com",
            "city": "Indore",
            "state": "Madhya Pradesh",
            "causes": ["Women_Empowerment", "Healthcare"],
            "pan": "ABCDE0017F",
            "reg_num": "REG-NGO17-2026",
        },
    ]

    now = datetime.utcnow()
    created = 0
    skipped = 0

    for ngo in ngos:
        # Check if already exists
        result = db.execute(
            text("SELECT id FROM ngos WHERE phone_number = :phone"),
            {"phone": ngo["phone"]}
        )
        if result.fetchone():
            print(f"  Skipped {ngo['name']} (already exists)")
            skipped += 1
            continue

        ngo_id = str(uuid.uuid4())
        bank_account = json.dumps({
            "account_number": f"1234567890{ngo['phone'][-2:]}",
            "ifsc_code": "SBIN0001234",
            "account_holder_name": ngo["name"],
            "bank_name": "State Bank of India",
            "branch_name": f"{ngo['city']} Main Branch"
        })

        db.execute(
            text("""
                INSERT INTO ngos (
                    id, registration_number, pan, name, description,
                    address, city, state, phone_number, email,
                    password_hash, is_active, causes, bank_account,
                    rating_overall, rating_compliance, rating_efficiency,
                    rating_transparency, rating_legal_history,
                    status, kyc_status, created_at, updated_at
                ) VALUES (
                    :id, :reg_num, :pan, :name, :description,
                    :address, :city, :state, :phone, :email,
                    :password_hash, :is_active, :causes, :bank_account,
                    :rating_overall, :rating_compliance, :rating_efficiency,
                    :rating_transparency, :rating_legal_history,
                    :status, :kyc_status, :created_at, :updated_at
                )
            """),
            {
                "id": ngo_id,
                "reg_num": ngo["reg_num"],
                "pan": ngo["pan"],
                "name": ngo["name"],
                "description": f"Test NGO {ngo['name']} based in {ngo['city']} working on {', '.join(ngo['causes'])}",
                "address": f"123 Main Road, {ngo['city']}",
                "city": ngo["city"],
                "state": ngo["state"],
                "phone": ngo["phone"],
                "email": ngo["email"],
                "password_hash": password_hash,
                "is_active": True,
                "causes": json.dumps(ngo["causes"]),
                "bank_account": bank_account,
                "rating_overall": 0.0,
                "rating_compliance": 0.0,
                "rating_efficiency": 0.0,
                "rating_transparency": 0.0,
                "rating_legal_history": 0.0,
                "status": "pending",
                "kyc_status": "pending",
                "created_at": now,
                "updated_at": now,
            }
        )
        created += 1
        print(f"  Created {ngo['name']} ({ngo['phone']}) - {ngo['city']} - {ngo['causes']}")

    db.commit()
    print(f"\nDone: Created {created}, Skipped {skipped}")

    # Verify
    result = db.execute(text("SELECT name, phone_number, status, causes FROM ngos ORDER BY name"))
    print("\nAll NGOs in database:")
    for row in result:
        print(f"  {row[0]} | {row[1]} | {row[2]} | {row[3]}")

    db.close()


if __name__ == "__main__":
    main()
