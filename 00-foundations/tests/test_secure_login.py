import sys
from pathlib import Path

from fastapi.testclient import TestClient

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"
sys.path.insert(0, str(EXAMPLES_DIR))

from secure_login import app

client = TestClient(app)


def test_login_with_valid_credentials():
    response = client.post(
        "/login",
        json={
            "email": "alice@example.com",
            "password": "MyPassword123"
        }
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Login successful"}


def test_login_with_wrong_password():
    response = client.post(
        "/login",
        json={
            "email": "alice@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Invalid email or password"
    }

def test_login_with_nonexistent_account():
    response = client.post(
        "/login",
        json={
            "email": "bob@example.com",
            "password": "Anything123"
        }
    )

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Invalid email or password"
    }

def test_wrong_password_and_nonexistent_account_return_same_response():
    wrong_password_response = client.post(
        "/login",
        json={
            "email": "alice@example.com",
            "password": "WrongPassword123"
        }
    )

    nonexistent_account_response = client.post(
        "/login",
        json={
            "email": "bob@example.com",
            "password": "Anything123"
        }
    )

    assert (
        wrong_password_response.status_code
        == nonexistent_account_response.status_code
    )

    assert (
        wrong_password_response.json()
        == nonexistent_account_response.json()
    )

def test_login_rejects_invalid_email_format():
    response = client.post(
        "/login",
        json={
            "email": "not-an-email",
            "password": "MyPassword123"
        }
    )

    assert response.status_code == 422