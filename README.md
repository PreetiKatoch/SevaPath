# NGO Donation Platform

A secure, transparent platform for charitable donations to verified NGOs with fraud detection, automated receipts, and regulatory compliance.

## Features

- NGO rating and verification system
- Fraud detection for QR codes and VPAs
- Automated tax-compliant receipt generation
- Multi-language support
- Payment gateway integration
- Comprehensive audit logging
- Privacy-focused donor management

## Tech Stack

- **Frontend**: React Native/Expo (SevaPath mobile app)
- **Backend**: FastAPI (Python 3.13+)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Cache**: Redis
- **Testing**: pytest, Hypothesis (property-based testing)
- **Code Quality**: Black, Flake8, mypy, isort

## Setup

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 14+
- Redis 6+

### Installation

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. Initialize the database:
   ```bash
   alembic upgrade head
   ```

6. Run the application:
   ```bash
   python -m src.main
   ```

The API will be available at `http://localhost:8000`

## Running the Server

### Quick Start

**Option 1: Regular Terminal**
```bash
python -m src.main
```

**Option 2: Using Batch File (Windows)**
```cmd
run_server.bat
```

**Option 3: Background (PowerShell)**
```powershell
.\start_server.ps1
```

The server will be available at `http://localhost:8000`

### Running in Background

For production or to keep the server running after closing the terminal, see [RUNNING_IN_BACKGROUND.md](RUNNING_IN_BACKGROUND.md) for detailed instructions on:
- PowerShell background jobs
- Windows Task Scheduler
- NSSM (Windows Service)
- Full Windows Service setup

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test types
pytest -m unit
pytest -m property
pytest -m integration
```

### Code Quality

```bash
# Format code
black src tests

# Sort imports
isort src tests

# Lint
flake8 src tests

# Type checking
mypy src
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration management
│   ├── database.py          # Database setup
│   ├── redis_client.py      # Redis client
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic
│   ├── api/                 # API routes
│   └── utils/               # Utilities
├── tests/
│   ├── conftest.py          # Test fixtures
│   └── test_*.py            # Test files
├── alembic/                 # Database migrations
├── requirements.txt         # Python dependencies
├── pytest.ini               # Pytest configuration
├── pyproject.toml           # Tool configuration
└── .env.example             # Environment template
```

## License

Proprietary - All rights reserved


## Mobile App (SevaPath)

### React Native/Expo Mobile Application

The platform uses a React Native mobile app (SevaPath) that connects to the FastAPI backend.

**Features:**
- Donor registration and authentication
- NGO search and filtering
- Donation flow with payment integration
- Donation history and receipts
- User profile management
- Vedic astrology features (Dasha periods, recommendations)
- Privacy settings

**Start SevaPath:**
```bash
cd SevaPath
npm install
npm start
```

**Backend API:**
- API-only backend (no HTML templates)
- RESTful endpoints for all features
- JWT authentication
- Automatic API documentation at http://localhost:8000/docs

## API Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Running in Background

### Quick Start (PowerShell)
```powershell
# Start server in background
.\start_server.ps1

# Stop server
.\stop_server.ps1
```

### Production Setup
See [RUNNING_IN_BACKGROUND.md](RUNNING_IN_BACKGROUND.md) for:
- Windows Task Scheduler setup
- NSSM service installation
- Windows Service configuration

## Database Management

### Dump Database
```bash
# Dump all tables to JSON
python dump_database.py --format json --output backup.json

# Dump specific tables to CSV
python dump_database.py --format csv --tables donors donations --output data.csv

# Dump to SQL
python dump_database.py --format sql --output backup.sql
```

See [DATABASE_DUMP_GUIDE.md](DATABASE_DUMP_GUIDE.md) for more options.

## Troubleshooting

### Donor Login Issues
See [LOGIN_TROUBLESHOOTING.md](LOGIN_TROUBLESHOOTING.md)

Quick fix for unverified donors:
```bash
python verify_donor.py <donor_name>
```

### NGO Registration
1. Register at http://localhost:8000/ngo/register
2. Wait for compliance officer verification
3. Login at http://localhost:8000/ngo/login

## Documentation

- [Setup Guide](SETUP_GUIDE.md) - Detailed setup instructions
- [Quick Start Guide](QUICK_START_GUIDE.md) - Get started quickly
- [Donor UI Summary](DONOR_UI_IMPLEMENTATION_SUMMARY.md) - Donor interface details
- [NGO UI Summary](NGO_UI_IMPLEMENTATION_SUMMARY.md) - NGO interface details
- [Database Dump Guide](DATABASE_DUMP_GUIDE.md) - Database export options
- [Running in Background](RUNNING_IN_BACKGROUND.md) - Background server setup
- [Login Troubleshooting](LOGIN_TROUBLESHOOTING.md) - Fix login issues

## Project Structure

```
.
├── src/
│   ├── api/              # API route handlers
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   ├── middleware/       # Authentication, logging
│   └── utils/            # Utilities (encryption, OTP, storage)
├── SevaPath/             # React Native mobile app
│   ├── app/              # App screens and navigation
│   ├── components/       # Reusable components
│   ├── constants/        # API configuration
│   ├── services/         # API service layer
│   └── assets/           # Images, fonts
├── tests/                # Test files
├── alembic/              # Database migrations
└── docs/                 # Additional documentation
```
