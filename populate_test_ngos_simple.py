"""Simple test to create one NGO"""
import sys
sys.path.insert(0, '.')

print("Starting...")

try:
    from src.database import SessionLocal
    from src.models.ngo import NGO, NGOStatus
    from src.utils.auth import hash_password
    import uuid
    from datetime import datetime, date
    
    print("Imports successful")
    
    db = SessionLocal()
    print("Database connection successful")
    
    ngo = NGO(
        id=str(uuid.uuid4()),
        name="Test NGO Simple",
        registration_number="TEST-SIMPLE-001",
        pan="AABCT9999T",
        description="Test NGO",
        address="Test Address",
        city="Test City",
        state="Test State",
        phone_number="+919999999999",
        email="test@test.org",
        website="https://test.org",
        password_hash=hash_password("TestNGO123!"),
        is_active=True,
        causes=["education"],
        rating_overall=4.5,
        rating_compliance=4.5,
        rating_efficiency=4.5,
        rating_transparency=4.5,
        rating_legal_history=4.5,
        rating_last_updated=date.today(),
        status=NGOStatus.APPROVED,
        verified_at=datetime.utcnow(),
        verified_by="TEST"
    )
    
    print("NGO object created")
    
    db.add(ngo)
    print("NGO added to session")
    
    db.commit()
    print("Committed to database")
    
    print(f"✓ Created NGO: {ngo.name} ({ngo.id})")
    
    db.close()
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
