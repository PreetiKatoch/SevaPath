# Technology Stack & Framework Documentation

## Architecture Overview

This is a **mobile-first application** with:
- **Frontend**: React Native/Expo mobile app (SevaPath)
- **Backend**: FastAPI API-only server

## Backend Framework: **FastAPI** 🚀

Your backend is built with **FastAPI**, a modern, high-performance Python web framework.

---

## Why FastAPI?

FastAPI is **NOT Django**. It's a newer, faster alternative with these advantages:

### Key Differences from Django

| Feature | FastAPI | Django |
|---------|---------|--------|
| **Type** | Async micro-framework | Sync full-stack framework |
| **Performance** | Very fast (comparable to Node.js/Go) | Moderate |
| **API Focus** | API-first design | Full-stack (templates + API) |
| **Documentation** | Auto-generated (OpenAPI/Swagger) | Manual |
| **Type Hints** | Native Python type hints | Limited |
| **Async Support** | Native async/await | Added later (limited) |
| **Learning Curve** | Moderate | Steeper |
| **ORM** | Bring your own (SQLAlchemy) | Built-in Django ORM |

### FastAPI Advantages

✅ **Automatic API Documentation** - Interactive Swagger UI at `/docs`  
✅ **High Performance** - One of the fastest Python frameworks  
✅ **Type Safety** - Pydantic for request/response validation  
✅ **Async Support** - Native async/await for concurrent operations  
✅ **Modern Python** - Uses Python 3.11+ features  
✅ **Easy Testing** - Built-in test client  
✅ **Dependency Injection** - Clean, testable code  

---

## Complete Tech Stack

### Frontend (Mobile App)

```json
{
  "name": "SevaPath",
  "framework": "React Native",
  "platform": "Expo ~54.0.30",
  "language": "TypeScript ~5.9.2",
  "ui": "React Native Paper ^5.14.5",
  "navigation": "Expo Router",
  "storage": "AsyncStorage",
  "http": "fetch API"
}
```

**SevaPath Features:**
- Cross-platform (iOS, Android, Web)
- TypeScript for type safety
- Material Design UI (React Native Paper)
- File-based routing (Expo Router)
- Secure token storage (AsyncStorage)
- API service layer with error handling

**Key Files:**
- `SevaPath/constants/api.ts` - API endpoint configuration
- `SevaPath/services/api.service.ts` - API service with 30+ methods
- `SevaPath/app/` - All app screens
- `SevaPath/components/` - Reusable components

### Backend Framework & Server

```python
# Web Framework
fastapi==0.115.5              # Modern async web framework
uvicorn[standard]==0.32.1     # ASGI server (production-ready)
python-multipart==0.0.20      # File upload support
```

**FastAPI Features Used:**
- RESTful API endpoints
- Automatic OpenAPI/Swagger documentation
- Request/response validation with Pydantic
- Dependency injection for auth
- Background tasks
- WebSocket support (if needed)
- CORS middleware

### Database Layer

```python
# ORM & Database
sqlalchemy==2.0.36            # SQL toolkit and ORM
psycopg2-binary==2.9.10       # PostgreSQL adapter
alembic==1.14.0               # Database migrations
```

**Database:**
- **ORM**: SQLAlchemy 2.0 (not Django ORM)
- **Database**: PostgreSQL (production-ready)
  - Migrated from SQLite to PostgreSQL
  - 17 tables with proper relationships
  - Enum types for status fields
  - Full-text search capabilities
- **Migrations**: Alembic (10 migrations applied)
  - Initial schema
  - Seed data
  - NGO authentication
  - Rating history
  - Fraud alerts
  - API integration
  - Scheduling features
  - Encrypted field constraints fix
  - Audit log resource_id length fix

### Caching & Session Management

```python
# Redis
redis==5.2.0                  # Redis client
hiredis==3.0.0                # High-performance Redis parser
```

**Redis Used For:**
- Session storage
- Rate limiting
- Caching frequently accessed data
- Temporary data storage

### Authentication & Security

```python
# Auth & Security
pyjwt==2.10.1                 # JWT token generation
passlib[bcrypt]==1.7.4        # Password hashing
python-jose[cryptography]==3.3.0  # JWT encoding/decoding
cryptography==44.0.0          # PII encryption (Fernet)
```

**Security Features:**
- JWT Bearer tokens (not Django sessions)
- Bcrypt password hashing
- Fernet encryption for PII
- API key authentication
- HMAC webhook signatures

### Data Validation & Configuration

```python
# Validation & Config
pydantic==2.10.3              # Data validation
pydantic-settings==2.6.1      # Settings management
python-dotenv==1.0.1          # Environment variables
```

**Pydantic Used For:**
- Request/response schemas
- Data validation
- Type checking
- Settings management

### Testing

```python
# Testing
pytest==8.3.4                 # Test framework
pytest-asyncio==0.24.0        # Async test support
pytest-cov==6.0.0             # Coverage reporting
hypothesis==6.122.3           # Property-based testing
httpx==0.28.1                 # Async HTTP client for tests
```

**Testing Stack:**
- **Framework**: pytest (not Django TestCase)
- **Property Testing**: Hypothesis
- **Coverage**: pytest-cov
- **API Testing**: httpx

### Code Quality

```python
# Code Quality
black==24.10.0                # Code formatter
flake8==7.1.1                 # Linter
mypy==1.13.0                  # Type checker
isort==5.13.2                 # Import sorter
```

### Utilities

```python
# Utilities
python-dateutil==2.9.0.post0  # Date manipulation
convertdate==2.4.0            # Hindu calendar conversion
reportlab==4.2.5              # PDF generation
pillow==11.0.0                # Image processing
```

---

## Architecture Pattern

### FastAPI Architecture (4-Layer)

```
┌─────────────────────────────────────┐
│         API Layer (FastAPI)         │
│  - Route handlers                   │
│  - Request/response validation      │
│  - Authentication middleware        │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│       Service Layer (Business)      │
│  - Business logic                   │
│  - Calculations                     │
│  - External API calls               │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│      Data Layer (SQLAlchemy)        │
│  - Database queries                 │
│  - ORM models                       │
│  - Transactions                     │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│         Database (SQLite/PG)        │
└─────────────────────────────────────┘
```

### Directory Structure

```
# Backend (API-only)
src/
├── main.py                 # FastAPI app initialization
├── config.py               # Settings (Pydantic)
├── database.py             # SQLAlchemy setup
├── redis_client.py         # Redis connection
│
├── api/                    # API route handlers (controllers)
│   ├── auth.py
│   ├── donor.py
│   ├── donation.py
│   ├── ngo.py
│   ├── vedic_astrology.py
│   └── ...
│
├── services/               # Business logic layer
│   ├── auth_service.py
│   ├── donation_service.py
│   ├── scheduling_engine.py
│   └── ...
│
├── models/                 # SQLAlchemy ORM models
│   ├── donor.py
│   ├── donation.py
│   └── ...
│
├── schemas/                # Pydantic schemas (validation)
│   ├── auth.py
│   ├── donation.py
│   └── ...
│
├── middleware/             # Custom middleware
│   └── auth.py
│
└── utils/                  # Utility functions
    ├── encryption.py
    ├── validation.py
    └── ...

# Frontend (Mobile App)
SevaPath/
├── app/                    # App screens (Expo Router)
│   ├── SignInContent.tsx   # Authentication
│   ├── ngos.tsx            # NGO list
│   ├── donate.tsx          # Donation flow
│   ├── AstroSeva.tsx       # Vedic astrology
│   └── (tabs)/             # Tab navigation
│       ├── history.tsx     # Donation history
│       └── profile.tsx     # User profile
│
├── components/             # Reusable components
│   └── ...
│
├── constants/              # Configuration
│   └── api.ts              # API endpoints
│
├── services/               # API service layer
│   └── api.service.ts      # API methods
│
└── assets/                 # Images, fonts
    └── ...
```

---

## FastAPI vs Django Comparison

### Request Handling

**FastAPI:**
```python
from fastapi import APIRouter, Depends
from src.schemas.donation import DonationRequest
from src.services.donation_service import DonationService

router = APIRouter()

@router.post("/api/donations")
async def create_donation(
    data: DonationRequest,  # Auto-validated by Pydantic
    current_user: User = Depends(get_current_user)
):
    service = DonationService()
    return await service.create_donation(data, current_user)
```

**Django:**
```python
from django.views import View
from django.http import JsonResponse

class DonationView(View):
    def post(self, request):
        # Manual validation
        data = json.loads(request.body)
        # Manual auth check
        user = request.user
        # Business logic
        return JsonResponse(result)
```

### Data Validation

**FastAPI (Pydantic):**
```python
from pydantic import BaseModel, Field

class DonationRequest(BaseModel):
    amount: float = Field(gt=0)
    ngo_id: str
    payment_method: PaymentMethod
```

**Django:**
```python
from django import forms

class DonationForm(forms.Form):
    amount = forms.DecimalField(min_value=0)
    ngo_id = forms.CharField()
    payment_method = forms.ChoiceField(choices=PAYMENT_METHODS)
```

### Database Models

**FastAPI (SQLAlchemy):**
```python
from sqlalchemy import Column, String, Float
from src.database import Base

class Donation(Base):
    __tablename__ = "donations"
    id = Column(String(36), primary_key=True)
    amount = Column(Float, nullable=False)
```

**Django:**
```python
from django.db import models

class Donation(models.Model):
    id = models.UUIDField(primary_key=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
```

---

## Key FastAPI Concepts

### 1. Dependency Injection

```python
from fastapi import Depends

def get_current_user(token: str = Depends(oauth2_scheme)):
    # Decode and validate token
    return user

@app.get("/donations")
async def get_donations(user: User = Depends(get_current_user)):
    # user is automatically injected
    return donations
```

### 2. Pydantic Schemas

```python
class DonationResponse(BaseModel):
    id: str
    amount: float
    status: DonationStatus
    created_at: datetime
    
    class Config:
        from_attributes = True  # Allow ORM models
```

### 3. Async/Await

```python
@app.get("/donations")
async def get_donations():
    # Can use await for async operations
    donations = await fetch_donations_async()
    return donations
```

### 4. Background Tasks

```python
from fastapi import BackgroundTasks

@app.post("/donations")
async def create_donation(
    data: DonationRequest,
    background_tasks: BackgroundTasks
):
    donation = create_donation(data)
    background_tasks.add_task(send_receipt_email, donation.id)
    return donation
```

---

## Running the Application

### Development

```bash
# Using uvicorn directly
uvicorn src.main:app --reload --port 8000

# Using Python
python -m uvicorn src.main:app --reload

# Using the main.py script
python src/main.py
```

### Production

```bash
# With multiple workers
uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4

# With Gunicorn (recommended)
gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

---

## API Documentation

FastAPI automatically generates interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

This is a HUGE advantage over Django - no manual documentation needed!

---

## Migration from Django

If you're familiar with Django, here's the mapping:

| Django | FastAPI Equivalent |
|--------|-------------------|
| `django.views.View` | `@app.get()` / `@app.post()` decorators |
| `django.db.models.Model` | SQLAlchemy `Base` class |
| `django.forms.Form` | Pydantic `BaseModel` |
| `django.contrib.auth` | Custom JWT auth with `python-jose` |
| `django.core.management` | Custom CLI scripts |
| `django.test.TestCase` | `pytest` with `httpx` |
| `django.middleware` | FastAPI middleware |
| `settings.py` | `config.py` with Pydantic Settings |
| `manage.py migrate` | `alembic upgrade head` |

---

## Performance Comparison

**Requests per second (approximate):**
- FastAPI: ~20,000 req/s
- Django: ~1,000 req/s
- Flask: ~2,000 req/s

FastAPI is **20x faster** than Django for API workloads!

---

## When to Use FastAPI vs Django

### Use FastAPI When:
✅ Building APIs (REST, GraphQL)  
✅ Need high performance  
✅ Want automatic documentation  
✅ Using async operations  
✅ Type safety is important  
✅ Microservices architecture  

### Use Django When:
✅ Building traditional web apps with templates  
✅ Need Django admin panel  
✅ Want batteries-included approach  
✅ Team familiar with Django  
✅ Need Django ecosystem (packages)  

---

## Summary

Your application uses:

🚀 **FastAPI** - Modern async web framework  
🗄️ **SQLAlchemy** - Powerful ORM (not Django ORM)  
💾 **PostgreSQL** - Production-ready database (migrated from SQLite)  
🔐 **JWT** - Token-based auth (not Django sessions)  
✅ **Pydantic** - Data validation (not Django forms)  
🧪 **pytest** - Testing (not Django TestCase)  
📦 **Alembic** - Migrations (10 migrations applied)  
⚡ **Redis** - Caching and sessions  
📄 **Uvicorn** - ASGI server (not Django's WSGI)  
☁️ **AWS** - Cloud infrastructure (ECS, RDS, ElastiCache)  
🐳 **Docker** - Containerization  
🔄 **CI/CD** - Automated deployments via CodePipeline  

**Bottom Line**: This is a **modern, high-performance API-first architecture** using FastAPI, not Django!

---

## Deployment & Infrastructure

### Cloud Platform: AWS

**Deployment Options:**
1. **AWS ECS/Fargate** (Recommended for Production)
   - Container-based deployment
   - Auto-scaling
   - Zero-downtime deployments
   - Load balancing

2. **AWS Elastic Beanstalk** (Quick Start)
   - Managed platform
   - Easy deployment
   - Auto-scaling

3. **AWS EC2** (Full Control)
   - Custom configurations
   - Direct server access

**AWS Services Used:**
- **ECS/Fargate**: Application hosting
- **RDS PostgreSQL**: Managed database
- **ElastiCache Redis**: Managed caching
- **ECR**: Docker image registry
- **S3**: Static files and backups
- **CloudWatch**: Logging and monitoring
- **Secrets Manager**: Secure credential storage
- **Application Load Balancer**: Traffic distribution
- **Route 53**: DNS management
- **Certificate Manager**: SSL/TLS certificates
- **CodePipeline**: CI/CD automation
- **CodeBuild**: Build automation

**Estimated Monthly Costs:**
- Development: $75-100/month
- Production: $200-250/month

### CI/CD Pipeline

**Automated Deployment:**
```
Git Push → CodePipeline → CodeBuild → ECR → ECS Deploy
```

**Deployment Scripts:**
- `scripts/aws-setup.sh` - Initialize AWS resources
- `scripts/build-and-push.sh` - Build and push Docker images
- `scripts/deploy.sh` - Deploy to ECS with monitoring
- `scripts/run-migrations.sh` - Run database migrations

**Deployment Time:**
- Manual: 3-5 minutes
- Automated (CI/CD): 5-10 minutes
- Zero-downtime rolling updates

### Docker Configuration

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD alembic upgrade head && uvicorn src.main:app --host 0.0.0.0 --port 8000
```

---

## Recent Updates & Fixes

### PostgreSQL Migration (December 2024)

**Completed:**
- ✅ Migrated from SQLite to PostgreSQL
- ✅ Schema migration (17 tables)
- ✅ Fixed enum value handling (SQLAlchemy)
- ✅ Removed UNIQUE constraints on encrypted fields
- ✅ Increased audit_log.resource_id length for session tokens
- ✅ All tests passing with PostgreSQL

**Key Fixes:**
1. **Enum Handling**: Added `values_callable` to all enum columns
   - Fixed: `invalid input value for enum languageenum: "ENGLISH"`
   - Solution: Use enum values (e.g., "en") instead of names (e.g., "ENGLISH")

2. **Encrypted Fields**: Removed database-level UNIQUE constraints
   - Issue: Fernet encryption is non-deterministic
   - Solution: Application-level uniqueness checking

3. **Audit Logs**: Increased resource_id from VARCHAR(36) to VARCHAR(100)
   - Issue: Session tokens (44 chars) exceeded UUID length (36 chars)
   - Solution: Increased column length to accommodate session tokens

### Test Data

**NGOs Created:**
- 20 NGOs across 10 different states
- 20 NGOs in Himachal Pradesh
- Total: 40 NGOs with diverse causes
- All APPROVED and ready for donations

**Causes Covered:**
- Education (6 NGOs)
- Healthcare (6 NGOs)
- Environment (6 NGOs)
- Women Empowerment (6 NGOs)
- Child Welfare (4 NGOs)
- Animal Welfare (4 NGOs)
- Disaster Relief (4 NGOs)
- Rural Development (4 NGOs)

**Donors Created:**
- 3 test donors with encrypted PII
- All verified and active
- Ready for donation testing

---

## Documentation

**Deployment Guides:**
- `AWS_DEPLOYMENT_GUIDE.md` - Complete AWS deployment guide
- `AWS_QUICK_START.md` - Quick reference for AWS deployment
- `POSTGRES_MIGRATION_GUIDE.md` - PostgreSQL migration instructions

**Fix Documentation:**
- `DONOR_REGISTRATION_FIX.md` - Encrypted field constraints fix
- `DONOR_REGISTRATION_ENUM_FIX.md` - Enum value handling fix
- `DONOR_LOGIN_FIX.md` - Audit log resource_id fix

**API Documentation:**
- `API_DOCUMENTATION.md` - Complete API reference
- Interactive Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

**Database Documentation:**
- `DATABASE_SCHEMA.md` - Complete database schema
- `DATABASE_TABLES_SUMMARY.md` - Table summaries

---

## Development Workflow

### Local Development

```bash
# 1. Set up environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure database
# Update .env with PostgreSQL connection string
DATABASE_URL=postgresql://user:password@localhost:5432/dbname

# 3. Run migrations
alembic upgrade head

# 4. Start server
uvicorn src.main:app --reload

# 5. Access application
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_donation.py

# Run property-based tests
pytest tests/ -k "property"
```

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint code
flake8 src/ tests/

# Type check
mypy src/
```

---

## Performance Characteristics

**Request Handling:**
- ~20,000 requests/second (FastAPI)
- Async/await for concurrent operations
- Connection pooling for database
- Redis caching for frequently accessed data

**Database:**
- PostgreSQL with proper indexing
- Connection pooling (5 connections + 5 overflow)
- Prepared statements via SQLAlchemy
- Efficient queries with eager loading

**Security:**
- JWT token-based authentication
- Bcrypt password hashing (12 rounds)
- Fernet encryption for PII
- CORS middleware
- Rate limiting via Redis
- SQL injection prevention (ORM)
- XSS protection (template escaping)

---

## Monitoring & Observability

**CloudWatch Integration:**
- Application logs: `/ecs/ngo-donation`
- Metrics: CPU, memory, request count
- Alarms: High CPU, failed deployments
- Dashboards: Real-time monitoring

**Health Checks:**
- Endpoint: `/health`
- Database connectivity check
- Redis connectivity check
- Service status

**Logging:**
- Structured logging with Python logging
- Log levels: DEBUG, INFO, WARNING, ERROR
- Request/response logging
- Error tracking with stack traces

---
