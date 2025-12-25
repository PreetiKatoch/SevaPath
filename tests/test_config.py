"""Tests for configuration module"""
import pytest
from src.config import Settings


def test_settings_loads_from_env():
    """Test that settings can be instantiated"""
    # This will use .env file if present, or defaults
    settings = Settings(
        secret_key="test-secret",
        database_url="postgresql://test:test@localhost/test",
        redis_url="redis://localhost:6379/0",
        encryption_key="test-encryption-key"
    )
    
    assert settings.app_name == "NGO Donation Platform"
    assert settings.secret_key == "test-secret"
    assert settings.algorithm == "HS256"


def test_allowed_origins_list_parsing():
    """Test that allowed origins are parsed correctly"""
    settings = Settings(
        secret_key="test",
        database_url="postgresql://test:test@localhost/test",
        redis_url="redis://localhost:6379/0",
        encryption_key="test-key",
        allowed_origins="http://localhost:3000,http://localhost:8000"
    )
    
    origins = settings.allowed_origins_list
    assert len(origins) == 2
    assert "http://localhost:3000" in origins
    assert "http://localhost:8000" in origins
