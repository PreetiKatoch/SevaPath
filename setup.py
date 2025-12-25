"""Setup script for NGO Donation Platform"""
from setuptools import setup, find_packages

setup(
    name="ngo-donation-platform",
    version="1.0.0",
    description="NGO Donation Platform - Secure charitable donations",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "fastapi>=0.115.0",
        "uvicorn[standard]>=0.32.0",
        "sqlalchemy>=2.0.0",
        "psycopg2-binary>=2.9.0",
        "redis>=5.0.0",
        "pydantic>=2.0.0",
        "pydantic-settings>=2.0.0",
        "python-dotenv>=1.0.0",
        "alembic>=1.14.0",
        "pytest>=8.0.0",
        "hypothesis>=6.0.0",
    ],
)
