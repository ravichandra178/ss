"""Basic tests for the OTT platform API."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Health check should return ok."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_brand_endpoint():
    """Brand settings should be returnable."""
    response = client.get("/api/v1/brand")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "tagline" in data


def test_create_video():
    """Create a video via the catalog API."""
    response = client.post(
        "/api/v1/catalog",
        json={"title": "Test Movie", "release_year": 2024},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Movie"
    assert "id" in data


def test_list_videos():
    """List videos should return created videos."""
    response = client.get("/api/v1/catalog")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_get_video():
    """Get a specific video by ID."""
    # First create a video
    create_resp = client.post(
        "/api/v1/catalog",
        json={"title": "GetTest", "release_year": 2023},
    )
    video_id = create_resp.json()["id"]
    # Then get it
    response = client.get(f"/api/v1/catalog/{video_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "GetTest"


def test_auth_send_otp():
    """Send OTP endpoint."""
    response = client.post("/api/v1/auth/send-otp", json={"contact": "test@example.com"})
    assert response.status_code == 202


def test_auth_verify_otp():
    """Verify OTP endpoint."""
    response = client.post("/api/v1/auth/verify-otp", json={"contact": "test@example.com", "code": "123456"})
    assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
