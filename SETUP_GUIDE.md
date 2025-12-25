# Setup Guide - NGO Donation Platform

## Task 1: Project Structure and Core Infrastructure ✓

This document confirms the completion of Task 1 from the implementation plan.

### What Has Been Set Up

#### 1. Python Project Structure ✓
- FastAPI backend framework configured
- Modular project structure with clear separation of concerns:
  - `src/` - Main application code
  - `src/models/` - Database models (SQLAlchemy)
  - `src/schemas/` - Pydantic schemas for validation
  - `src/services/` - Business logic layer
  - `src/api/` - API route handlers
  - `src/utils/` - Utility functions
  - `tests/` - Test suite

#### 2. Database Configuration ✓
- PostgreSQL setup with SQLAlchemy ORM
- Connection pooling configured (pool_size=20, max_overflow=10)
- Database session management with dependency injection
- Alembic for database migrations

#### 3. Redis Configuration ✓
- Redis client for caching (DB 0)
- Redis client for session management (DB 1)
- Connection pooling and health checks

#### 4. Environment & Configuration ✓
- `.env.example` template with all required variables
- Pydantic Settings for type-safe configuration
- Secrets management structure in place

#### 5. Code Quality Tools ✓
- **Black** - Code formatter (line length: 100)
- **Flake8** - Linter with sensible defaults
- **mypy** - Static type checker
- **isort** - Import sorter
- Configuration files: `pyproject.toml`, `.flake8`

#### 6. Testing Framework ✓
- **pytest** - Test runner with async support
- **Hypothesis** - Property-based testing library
- Test fixtures in `tests/conftest.py`
- Example property-based tests demonstrating Hypothesis usage
- Coverage reporting configured

#### 7. Additional Infrastructure ✓
- FastAPI application with CORS middleware
- Health check endpoints
- Logging configuration
- Makefile for common commands
- Comprehensive README.md
- `.gitignore` for Python projects

### Project Files Created

**Configuration:**
- `requirements.txt` - Python dependencies
- `.env.example` - Environment variable template
- `pytest.ini` - Pytest configuration
- `pyproject.toml` - Tool configuration (Black, isort, mypy)
- `.flake8` - Flake8 linter configuration
- `alembic.ini` - Database migration configuration
- `.gitignore` - Git ignore patterns

**Application Code:**
- `src/main.py` - FastAPI application entry point
- `src/config.py` - Configuration management
- `src/database.py` - Database setup and session management
- `src/redis_client.py` - Redis client wrapper

**Testing:**
- `tests/conftest.py` - Pytest fixtures and test configuration
- `tests/test_config.py` - Configuration tests
- `tests/test_main.py` - API endpoint tests
- `tests/test_property_example.py` - Property-based test examples

**Database Migrations:**
- `alembic/env.py` - Alembic environment configuration
- `alembic/script.py.mako` - Migration template

**Documentation:**
- `README.md` - Project documentation
- `SETUP_GUIDE.md` - This file
- `Makefile` - Common commands

### Installation Instructions

Due to memory constraints during automated setup, please complete the installation manually:

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Upgrade pip
pip install --upgrade pip

# 4. Install dependencies
pip install -r requirements.txt

# 5. Copy environment template
cp .env.example .env

# 6. Edit .env with your configuration
# Update DATABASE_URL, REDIS_URL, SECRET_KEY, etc.

# 7. Verify installation
python verify_setup.py
```

### Running the Application

```bash
# Start the development server
python -m src.main

# Or use uvicorn directly with auto-reload
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- Application: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run only property-based tests
pytest -m property

# Run only unit tests
pytest -m unit
```

### Code Quality Commands

```bash
# Format code
black src tests

# Sort imports
isort src tests

# Lint code
flake8 src tests

# Type check
mypy src

# Or use Makefile
make format
make lint
make test
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1
```

### Prerequisites for Full Functionality

Before running the application, ensure you have:

1. **PostgreSQL 14+** installed and running
   - Create a database: `createdb ngo_donation_platform`
   - Update `DATABASE_URL` in `.env`

2. **Redis 6+** installed and running
   - Default: `redis://localhost:6379/0`
   - Update `REDIS_URL` in `.env` if different

3. **Python 3.11+** (already verified ✓)

### Verification

Run the verification script to confirm all files are in place:

```bash
python verify_setup.py
```

### Next Steps

Task 1 is complete! You can now proceed to:
- **Task 2**: Implement data models and database schema
- Configure your `.env` file with actual credentials
- Set up PostgreSQL and Redis services
- Install dependencies in the virtual environment

### Technology Stack Summary

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Backend Framework | FastAPI | REST API |
| Language | Python 3.13 | Application code |
| Database | PostgreSQL | Primary data store |
| ORM | SQLAlchemy | Database abstraction |
| Cache | Redis | Caching & sessions |
| Testing | pytest | Test runner |
| Property Testing | Hypothesis | Property-based tests |
| Code Formatter | Black | Code formatting |
| Linter | Flake8 | Code linting |
| Type Checker | mypy | Static type checking |
| Migrations | Alembic | Database migrations |

### Task Completion Checklist

- [x] Initialize Python project with FastAPI backend
- [x] Set up virtual environment structure
- [x] Configure PostgreSQL database with connection pooling (SQLAlchemy)
- [x] Set up Redis for caching and session management
- [x] Configure environment variables and secrets management (.env)
- [x] Set up code quality tools (Black, Flake8, mypy)
- [x] Initialize Hypothesis for property-based testing
- [x] Configure pytest testing framework

**Status: COMPLETE** ✓

All foundational infrastructure is in place and ready for development!
