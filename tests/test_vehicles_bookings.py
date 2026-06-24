import pytest
from app import models
from app.core.security import hash_password


def _make_admin(db):
    user = models.User(
        email="admin@example.com",
        full_name="Admin",
        hashed_password=hash_password("adminpass"),
        is_admin=True,
    )
    db.add(user)
    db.commit()
    return user


def _make_user(db, email="user@example.com"):
    user = models.User(
        email=email,
        full_name="Regular User",
        hashed_password=hash_password("userpass"),
    )
    db.add(user)
    db.commit()
    return user


def _token(client, email, password):
    res = client.post("/api/auth/login", data={"username": email, "password": password})
    return res.json()["access_token"]


def _add_vehicle(db):
    v = models.Vehicle(
        make="Toyota", model="Camry", year=2022,
        license_plate="ABC-1234", daily_rate=60.0, category="sedan"
    )
    db.add(v)
    db.commit()
    db.refresh(v)
    return v


# ── Vehicles ─────────────────────────────────────────────────────────

def test_list_vehicles_public(client, db):
    _add_vehicle(db)
    res = client.get("/api/vehicles/")
    assert res.status_code == 200
    assert len(res.json()) == 1


def test_create_vehicle_admin_only(client, db):
    _make_admin(db)
    token = _token(client, "admin@example.com", "adminpass")
    res = client.post("/api/vehicles/", json={
        "make": "Honda", "model": "Civic", "year": 2021,
        "license_plate": "XYZ-999", "daily_rate": 50.0, "category": "sedan"
    }, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 201
    assert res.json()["make"] == "Honda"


def test_create_vehicle_non_admin_forbidden(client, db):
    _make_user(db)
    token = _token(client, "user@example.com", "userpass")
    res = client.post("/api/vehicles/", json={
        "make": "Ford", "model": "Focus", "year": 2020,
        "license_plate": "LMN-555", "daily_rate": 45.0,
    }, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403


# ── Bookings ─────────────────────────────────────────────────────────

def test_create_booking_success(client, db):
    _make_user(db)
    _add_vehicle(db)
    token = _token(client, "user@example.com", "userpass")
    res = client.post("/api/bookings/", json={
        "vehicle_id": 1,
        "start_date": "2025-09-01T10:00:00",
        "end_date": "2025-09-04T10:00:00",
    }, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 201
    data = res.json()
    assert data["total_cost"] == 180.0   # 3 days * $60
    assert data["status"] == "confirmed"


def test_booking_overlap_rejected(client, db):
    _make_user(db)
    _add_vehicle(db)
    token = _token(client, "user@example.com", "userpass")
    headers = {"Authorization": f"Bearer {token}"}
    # First booking
    client.post("/api/bookings/", json={
        "vehicle_id": 1,
        "start_date": "2025-09-01T10:00:00",
        "end_date": "2025-09-05T10:00:00",
    }, headers=headers)
    # Overlapping booking should fail
    res = client.post("/api/bookings/", json={
        "vehicle_id": 1,
        "start_date": "2025-09-03T10:00:00",
        "end_date": "2025-09-07T10:00:00",
    }, headers=headers)
    assert res.status_code == 409


def test_cancel_booking(client, db):
    _make_user(db)
    _add_vehicle(db)
    token = _token(client, "user@example.com", "userpass")
    headers = {"Authorization": f"Bearer {token}"}
    booking = client.post("/api/bookings/", json={
        "vehicle_id": 1,
        "start_date": "2025-10-01T10:00:00",
        "end_date": "2025-10-03T10:00:00",
    }, headers=headers).json()
    res = client.patch(f"/api/bookings/{booking['id']}/cancel", headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"


def test_my_bookings(client, db):
    _make_user(db)
    _add_vehicle(db)
    token = _token(client, "user@example.com", "userpass")
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api/bookings/", json={
        "vehicle_id": 1,
        "start_date": "2025-11-01T10:00:00",
        "end_date": "2025-11-02T10:00:00",
    }, headers=headers)
    res = client.get("/api/bookings/my", headers=headers)
    assert res.status_code == 200
    assert len(res.json()) == 1
