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


def teardown_module():
    with engine.connect() as connection:
        connection.execute(text("TRUNCATE TABLE calculations RESTART IDENTITY CASCADE"))
        connection.execute(text("TRUNCATE TABLE users RESTART IDENTITY CASCADE"))
        connection.commit()


def get_auth_headers():
    unique = str(int(time.time() * 1000))

    client.post("/register", json={
        "username": f"calcuser_{unique}",
        "email": f"calcuser_{unique}@example.com",
        "password": "secret123"
    })

    response = client.post("/login", json={
        "email": f"calcuser_{unique}@example.com",
        "password": "secret123"
    })

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_calculation():
    headers = get_auth_headers()

    response = client.post("/calculations", json={
        "a": 10,
        "b": 5,
        "type": "Add"
    }, headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data["a"] == 10
    assert data["b"] == 5
    assert data["type"] == "Add"
    assert data["result"] == 15


def test_browse_calculations():
    headers = get_auth_headers()

    client.post("/calculations", json={
        "a": 8,
        "b": 2,
        "type": "Divide"
    }, headers=headers)

    response = client.get("/calculations", headers=headers)

    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 1


def test_read_calculation():
    headers = get_auth_headers()

    create_response = client.post("/calculations", json={
        "a": 4,
        "b": 5,
        "type": "Multiply"
    }, headers=headers)

    calc_id = create_response.json()["id"]

    response = client.get(f"/calculations/{calc_id}", headers=headers)

    assert response.status_code == 200
    assert response.json()["id"] == calc_id
    assert response.json()["result"] == 20


def test_update_calculation():
    headers = get_auth_headers()

    create_response = client.post("/calculations", json={
        "a": 10,
        "b": 5,
        "type": "Add"
    }, headers=headers)

    calc_id = create_response.json()["id"]

    response = client.put(f"/calculations/{calc_id}", json={
        "a": 9,
        "b": 3,
        "type": "Sub"
    }, headers=headers)

    assert response.status_code == 200
    assert response.json()["result"] == 6
    assert response.json()["type"] == "Sub"


def test_delete_calculation():
    headers = get_auth_headers()

    create_response = client.post("/calculations", json={
        "a": 7,
        "b": 3,
        "type": "Add"
    }, headers=headers)

    calc_id = create_response.json()["id"]

    response = client.delete(f"/calculations/{calc_id}", headers=headers)

    assert response.status_code == 200
    assert response.json()["message"] == "Calculation deleted successfully"

    check_response = client.get(f"/calculations/{calc_id}", headers=headers)
    assert check_response.status_code == 404


def test_invalid_divide_by_zero():
    headers = get_auth_headers()

    response = client.post("/calculations", json={
        "a": 10,
        "b": 0,
        "type": "Divide"
    }, headers=headers)

    assert response.status_code == 400
    assert "error" in response.json()


def test_unauthorized_calculations():
    response = client.get("/calculations")
    assert response.status_code == 401