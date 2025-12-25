"""Tests for API integration endpoints"""
import pytest
from fastapi import status
from src.models.ngo import NGO, NGOStatus
from src.models.donor import Donor
from src.models.donation import Donation, DonationStatus, PaymentMethod
from src.models.campaign import Campaign, CampaignStatus
from src.models.api_key import APIKey
from src.models.webhook import Webhook, WebhookEvent
from src.services.api_key_service import APIKeyService
from src.services.webhook_service import WebhookService
from src.utils.auth import create_access_token
from datetime import datetime, timedelta, date
import uuid


@pytest.fixture
def ngo_user(db_session):
    """Create a test NGO user"""
    ngo = NGO(
        id=str(uuid.uuid4()),
        registration_number="REG123",
        pan="ABCDE1234F",
        name="Test NGO",
        description="Test NGO Description",
        city="Mumbai",
        state="Maharashtra",
        phone_number="+919876543210",
        email="ngo@test.com",
        causes=["education", "health"],
        bank_account={"account_number": "1234567890", "ifsc": "TEST0001234"},
        status=NGOStatus.APPROVED,
        password_hash="hashed_password"
    )
    db_session.add(ngo)
    db_session.commit()
    db_session.refresh(ngo)
    return ngo


@pytest.fixture
def ngo_token(ngo_user):
    """Create JWT token for NGO"""
    return create_access_token({"sub": ngo_user.id, "role": "ngo"})


@pytest.fixture
def donor_user(db_session):
    """Create a test donor"""
    donor = Donor(
        id=str(uuid.uuid4()),
        pan="DONOR1234P",
        aadhaar="123456789012",
        name="Test Donor",
        email="donor@test.com",
        phone_number="+919876543211",
        password_hash="hashed_password",
        is_active=True
    )
    db_session.add(donor)
    db_session.commit()
    db_session.refresh(donor)
    return donor


@pytest.fixture
def sample_donation(db_session, ngo_user, donor_user):
    """Create a sample donation"""
    donation = Donation(
        id=str(uuid.uuid4()),
        transaction_id=f"TXN{uuid.uuid4().hex[:10]}",
        donor_id=donor_user.id,
        ngo_id=ngo_user.id,
        amount=1000.0,
        currency="INR",
        payment_method=PaymentMethod.UPI_VPA,
        payment_gateway="razorpay",
        status=DonationStatus.COMPLETED,
        completed_at=datetime.utcnow().date()
    )
    db_session.add(donation)
    db_session.commit()
    db_session.refresh(donation)
    return donation


# ============================================================================
# API Key Management Tests
# ============================================================================

def test_create_api_key(client, ngo_token):
    """Test creating an API key
    
    Requirements: 28.1, 28.2
    """
    response = client.post(
        "/api/v1/integration/api-keys",
        json={
            "name": "Test API Key",
            "description": "For testing",
            "rate_limit_per_minute": 60,
            "rate_limit_per_hour": 1000
        },
        headers={"Authorization": f"Bearer {ngo_token}"}
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Test API Key"
    assert data["description"] == "For testing"
    assert "api_key" in data  # Full key returned only on creation
    assert data["api_key"].startswith("ngo_")
    assert data["is_active"] is True


def test_list_api_keys(client, ngo_token, ngo_user, db_session):
    """Test listing API keys
    
    Requirements: 28.1
    """
    # Create some API keys
    for i in range(3):
        api_key, full_key = APIKeyService.create_api_key(
            db_session,
            ngo_user.id,
            type('obj', (object,), {
                'name': f'Key {i}',
                'description': f'Description {i}',
                'rate_limit_per_minute': 60,
                'rate_limit_per_hour': 1000,
                'expires_at': None
            })()
        )
    
    response = client.get(
        "/api/v1/integration/api-keys",
        headers={"Authorization": f"Bearer {ngo_token}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total"] == 3
    assert len(data["keys"]) == 3


def test_revoke_api_key(client, ngo_token, ngo_user, db_session):
    """Test revoking an API key
    
    Requirements: 28.1
    """
    # Create an API key
    api_key, full_key = APIKeyService.create_api_key(
        db_session,
        ngo_user.id,
        type('obj', (object,), {
            'name': 'Test Key',
            'description': 'Test',
            'rate_limit_per_minute': 60,
            'rate_limit_per_hour': 1000,
            'expires_at': None
        })()
    )
    
    response = client.post(
        f"/api/v1/integration/api-keys/{api_key.id}/revoke",
        headers={"Authorization": f"Bearer {ngo_token}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["is_active"] is False


# ============================================================================
# Webhook Management Tests
# ============================================================================

def test_create_webhook(client, ngo_token):
    """Test creating a webhook
    
    Requirements: 28.1
    """
    response = client.post(
        "/api/v1/integration/webhooks",
        json={
            "url": "https://example.com/webhook",
            "events": ["donation.completed", "donation.failed"],
            "max_retries": 3,
            "retry_delay_seconds": 60
        },
        headers={"Authorization": f"Bearer {ngo_token}"}
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["url"] == "https://example.com/webhook"
    assert "donation.completed" in data["events"]
    assert "secret" in data  # Secret returned only on creation
    assert data["is_active"] is True


def test_list_webhooks(client, ngo_token, ngo_user, db_session):
    """Test listing webhooks
    
    Requirements: 28.1
    """
    # Create some webhooks
    for i in range(2):
        WebhookService.create_webhook(
            db_session,
            ngo_user.id,
            type('obj', (object,), {
                'url': f'https://example.com/webhook{i}',
                'events': [WebhookEvent.DONATION_COMPLETED],
                'max_retries': 3,
                'retry_delay_seconds': 60
            })()
        )
    
    response = client.get(
        "/api/v1/integration/webhooks",
        headers={"Authorization": f"Bearer {ngo_token}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total"] == 2
    assert len(data["webhooks"]) == 2


# ============================================================================
# External API Tests (API Key Authentication)
# ============================================================================

def test_get_donations_with_api_key(client, ngo_user, donor_user, db_session):
    """Test getting donations via API key
    
    Requirements: 28.2, 28.3, 28.4
    Property 102: API authentication
    Property 103: API JSON response format
    """
    # Create API key
    api_key, full_key = APIKeyService.create_api_key(
        db_session,
        ngo_user.id,
        type('obj', (object,), {
            'name': 'Test Key',
            'description': 'Test',
            'rate_limit_per_minute': 60,
            'rate_limit_per_hour': 1000,
            'expires_at': None
        })()
    )
    
    # Create some donations
    for i in range(5):
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:10]}",
            donor_id=donor_user.id,
            ngo_id=ngo_user.id,
            amount=1000.0 * (i + 1),
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            status=DonationStatus.COMPLETED,
            completed_at=datetime.utcnow().date()
        )
        db_session.add(donation)
    db_session.commit()
    
    # Get donations via API
    response = client.get(
        "/api/v1/integration/external/donations",
        headers={"X-API-Key": full_key}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total"] == 5
    assert len(data["donations"]) == 5
    assert data["page"] == 1
    
    # Verify JSON format
    donation = data["donations"][0]
    assert "id" in donation
    assert "transaction_id" in donation
    assert "amount" in donation
    assert "currency" in donation
    assert "status" in donation


def test_get_donations_without_api_key(client):
    """Test that API requires authentication
    
    Requirements: 28.2
    Property 102: API authentication
    """
    response = client.get("/api/v1/integration/external/donations")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_donations_with_invalid_api_key(client):
    """Test that invalid API key is rejected
    
    Requirements: 28.2
    Property 102: API authentication
    """
    response = client.get(
        "/api/v1/integration/external/donations",
        headers={"X-API-Key": "invalid_key"}
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_donation_stats(client, ngo_user, donor_user, db_session):
    """Test getting donation statistics via API
    
    Requirements: 28.3, 28.4
    Property 103: API JSON response format
    """
    # Create API key
    api_key, full_key = APIKeyService.create_api_key(
        db_session,
        ngo_user.id,
        type('obj', (object,), {
            'name': 'Test Key',
            'description': 'Test',
            'rate_limit_per_minute': 60,
            'rate_limit_per_hour': 1000,
            'expires_at': None
        })()
    )
    
    # Create donations
    for i in range(10):
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:10]}",
            donor_id=donor_user.id,
            ngo_id=ngo_user.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            status=DonationStatus.COMPLETED,
            is_recurring=(i % 2 == 0),
            completed_at=datetime.utcnow().date()
        )
        db_session.add(donation)
    db_session.commit()
    
    # Get stats
    response = client.get(
        "/api/v1/integration/external/donations/stats",
        headers={"X-API-Key": full_key}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total_donations"] == 10
    assert data["total_amount"] == 10000.0
    assert data["average_donation"] == 1000.0
    assert data["currency"] == "INR"
    assert data["recurring_donations"] == 5
    assert data["one_time_donations"] == 5


def test_api_pagination(client, ngo_user, donor_user, db_session):
    """Test API pagination
    
    Requirements: 28.4
    """
    # Create API key
    api_key, full_key = APIKeyService.create_api_key(
        db_session,
        ngo_user.id,
        type('obj', (object,), {
            'name': 'Test Key',
            'description': 'Test',
            'rate_limit_per_minute': 60,
            'rate_limit_per_hour': 1000,
            'expires_at': None
        })()
    )
    
    # Create 25 donations
    for i in range(25):
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:10]}",
            donor_id=donor_user.id,
            ngo_id=ngo_user.id,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            status=DonationStatus.COMPLETED,
            completed_at=datetime.utcnow().date()
        )
        db_session.add(donation)
    db_session.commit()
    
    # Get first page
    response = client.get(
        "/api/v1/integration/external/donations?page=1&page_size=10",
        headers={"X-API-Key": full_key}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total"] == 25
    assert len(data["donations"]) == 10
    assert data["page"] == 1
    assert data["total_pages"] == 3
    
    # Get second page
    response = client.get(
        "/api/v1/integration/external/donations?page=2&page_size=10",
        headers={"X-API-Key": full_key}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["donations"]) == 10
    assert data["page"] == 2


def test_api_filtering(client, ngo_user, donor_user, db_session):
    """Test API filtering by status and campaign
    
    Requirements: 28.4
    """
    # Create API key
    api_key, full_key = APIKeyService.create_api_key(
        db_session,
        ngo_user.id,
        type('obj', (object,), {
            'name': 'Test Key',
            'description': 'Test',
            'rate_limit_per_minute': 60,
            'rate_limit_per_hour': 1000,
            'expires_at': None
        })()
    )
    
    # Create campaign
    campaign = Campaign(
        id=str(uuid.uuid4()),
        ngo_id=ngo_user.id,
        name="Test Campaign",
        description="Test",
        cause="education",
        target_amount=100000.0,
        current_amount=0.0,
        start_date=datetime.utcnow().date(),
        end_date=(datetime.utcnow() + timedelta(days=30)).date(),
        status=CampaignStatus.ACTIVE
    )
    db_session.add(campaign)
    db_session.commit()
    
    # Create donations with different statuses
    for i in range(5):
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TXN{uuid.uuid4().hex[:10]}",
            donor_id=donor_user.id,
            ngo_id=ngo_user.id,
            campaign_id=campaign.id if i < 3 else None,
            amount=1000.0,
            currency="INR",
            payment_method=PaymentMethod.UPI_VPA,
            payment_gateway="razorpay",
            status=DonationStatus.COMPLETED if i < 3 else DonationStatus.PENDING
        )
        db_session.add(donation)
    db_session.commit()
    
    # Filter by status
    response = client.get(
        "/api/v1/integration/external/donations?status=completed",
        headers={"X-API-Key": full_key}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total"] == 3
    
    # Filter by campaign
    response = client.get(
        f"/api/v1/integration/external/donations?campaign_id={campaign.id}",
        headers={"X-API-Key": full_key}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total"] == 3
