import pytest
from unittest.mock import patch
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_home_page(client):
    """Home page loads successfully."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Fake Profile Detector" in response.data


def test_predict_empty_username(client):
    """Submitting empty username via instagram mode shows error."""
    response = client.post("/predict", data={"mode": "instagram", "username": ""})
    assert response.status_code == 200
    assert b"Please enter a username" in response.data


def test_manual_genuine_profile(client):
    """Manual input with genuine-looking stats."""
    response = client.post("/predict", data={
        "mode": "manual",
        "manual_username": "realuser",
        "followers": "500",
        "following": "480",
        "posts": "70",
        "bio": "A real person",
    })
    assert response.status_code == 200
    assert b"realuser" in response.data
    assert b"Genuine Profile" in response.data


def test_manual_fake_profile(client):
    """Manual input with fake-looking stats."""
    response = client.post("/predict", data={
        "mode": "manual",
        "manual_username": "bot9999",
        "followers": "25000",
        "following": "10",
        "posts": "0",
        "bio": "",
    })
    assert response.status_code == 200
    assert b"bot9999" in response.data
    assert b"Fake" in response.data


def test_manual_invalid_numbers(client):
    """Non-numeric values show an error."""
    response = client.post("/predict", data={
        "mode": "manual",
        "manual_username": "test",
        "followers": "abc",
        "following": "100",
        "posts": "10",
    })
    assert response.status_code == 200
    assert b"must be numbers" in response.data


@patch("app.get_profile")
def test_instagram_profile_not_found(mock_get_profile, client):
    """Non-existent Instagram profile shows error."""
    mock_get_profile.return_value = {"error": "Profile '@noone' does not exist."}
    response = client.post("/predict", data={"mode": "instagram", "username": "noone"})
    assert response.status_code == 200
    assert b"does not exist" in response.data