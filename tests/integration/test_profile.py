import os
import time
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from main import app
from app.database import Base, get_db

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/fastapi_db"
)

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_module():
    Base.metadata.create_all(bind=engine)
    with engine.connect() as connection:
        connection.execute(text("TRUNCATE TABLE calculations RESTART IDENTITY CASCADE"))
        connection.execute(text("TRUNCATE TABLE users RESTART IDENTITY CASCADE"))
        connection.commit()


def get_auth_headers():
    unique = str(int(time.time() * 1000))

    client.post("/register", json={
        "username": f"profileuser_{unique}",
        "email": f"profileuser_{unique}@example.com",
        "password": "secret123"
    })

    response = client.post("/login", json={
        "email": f"profileuser_{unique}@example.com",
        "password": "secret123"
    })

    token = response.json()["access_token"]
    return {
        "Authorization": f"Bearer {token}",
        "email": f"profileuser_{unique}@example.com"
    }


def test_get_profile():
    auth = get_auth_headers()

    response = client.get("/users/me", headers={
        "Authorization": auth["Authorization"]
    })

    assert response.status_code == 200
    assert response.json()["email"] == auth["email"]


def test_update_profile():
    auth = get_auth_headers()
    unique = str(int(time.time() * 1000))

    response = client.put("/users/me", json={
        "username": f"updateduser_{unique}",
        "email": f"updateduser_{unique}@example.com"
    }, headers={
        "Authorization": auth["Authorization"]
    })

    assert response.status_code == 200
    assert response.json()["username"] == f"updateduser_{unique}"
    assert response.json()["email"] == f"updateduser_{unique}@example.com"


def test_change_password_and_login_again():
    auth = get_auth_headers()

    response = client.put("/users/me/password", json={
        "current_password": "secret123",
        "new_password": "newsecret123"
    }, headers={
        "Authorization": auth["Authorization"]
    })

    assert response.status_code == 200
    assert response.json()["message"] == "Password changed successfully"

    login_response = client.post("/login", json={
        "email": auth["email"],
        "password": "newsecret123"
    })

    assert login_response.status_code == 200
    assert "access_token" in login_response.json()


def test_change_password_wrong_current_password():
    auth = get_auth_headers()

    response = client.put("/users/me/password", json={
        "current_password": "wrongpassword",
        "new_password": "newsecret123"
    }, headers={
        "Authorization": auth["Authorization"]
    })

    assert response.status_code == 400
    assert response.json()["error"] == "Current password is incorrect"


def test_profile_requires_authentication():
    response = client.get("/users/me")
    assert response.status_code == 401