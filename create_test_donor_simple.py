"""Create a simple test donor for testing"""
from src.database import SessionLocal
from src.models.donor import Donor
from src.models.base import EncryptionHelper
from passlib.context import CryptContext
import uuid

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
encryption_helper = EncryptionHelper()

db = SessionLocal()

# Check if donor already exists
phone = "+919876543210"
existing = db.query(Donor).filter(
    Donor.phone_number_encrypted == encryption_helper.encrypt(phone)
).first()

if existing:
    print(f"✅ Test donor already exists: {existing.id}")
    print(f"   Phone: {phone}")
    print(f"   Password: testpass123")
else:
    # Create new donor
    donor = Donor(
        id=str(uuid.uuid4()),
        name="Test Donor",
        email_encrypted=encryption_helper.encrypt("testdonor@example.com"),
        phone_number_encrypted=encryption_helper.encrypt(phone),
        password_hash=pwd_context.hash("testpass123"),
        is_verified=True,
        is_active=True
    )
    
    db.add(donor)
    db.commit()
    db.refresh(donor)
    
    print(f"✅ Created test donor: {donor.id}")
    print(f"   Phone: {phone}")
    print(f"   Password: testpass123")

db.close()
