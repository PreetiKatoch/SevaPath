-- Initialize database for Docker deployment
-- This script runs automatically when the PostgreSQL container starts

-- Create database if it doesn't exist (handled by POSTGRES_DB env var)
-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE ngo_donation TO postgres;

-- Create schema if needed
-- CREATE SCHEMA IF NOT EXISTS public;

-- Note: Alembic migrations will handle table creation
-- This script is just for initial setup
