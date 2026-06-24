from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from app.models import BookingStatus


# ── Auth ──────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str


# ── User ─────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    is_active: bool
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ── Vehicle ───────────────────────────────────────────────────────────

class VehicleCreate(BaseModel):
    make: str
    model: str
    year: int
    license_plate: str
    daily_rate: float
    category: Optional[str] = "sedan"


class VehicleUpdate(BaseModel):
    daily_rate: Optional[float] = None
    is_available: Optional[bool] = None
    category: Optional[str] = None


class VehicleOut(BaseModel):
    id: int
    make: str
    model: str
    year: int
    license_plate: str
    daily_rate: float
    is_available: bool
    category: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Booking ───────────────────────────────────────────────────────────

class BookingCreate(BaseModel):
    vehicle_id: int
    start_date: datetime
    end_date: datetime


class BookingOut(BaseModel):
    id: int
    vehicle_id: int
    user_id: int
    start_date: datetime
    end_date: datetime
    total_cost: float
    status: BookingStatus
    created_at: datetime

    class Config:
        from_attributes = True
