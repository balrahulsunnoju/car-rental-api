from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app import models, schemas
from app.core.security import get_current_user

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


def _calculate_cost(vehicle: models.Vehicle, start, end) -> float:
    delta = end - start
    days = max(delta.days, 1)  # minimum 1 day charge
    return round(days * vehicle.daily_rate, 2)


def _check_overlap(db: Session, vehicle_id: int, start, end, exclude_id: int = None):
    """Return True if there is any confirmed/pending booking that overlaps the requested window."""
    query = db.query(models.Booking).filter(
        models.Booking.vehicle_id == vehicle_id,
        models.Booking.status.in_([
            models.BookingStatus.PENDING,
            models.BookingStatus.CONFIRMED,
        ]),
        models.Booking.start_date < end,
        models.Booking.end_date > start,
    )
    if exclude_id:
        query = query.filter(models.Booking.id != exclude_id)
    return query.first() is not None


@router.post("/", response_model=schemas.BookingOut, status_code=201)
def create_booking(
    payload: schemas.BookingCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if payload.end_date <= payload.start_date:
        raise HTTPException(status_code=400, detail="end_date must be after start_date")

    vehicle = db.query(models.Vehicle).filter(
        models.Vehicle.id == payload.vehicle_id
    ).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    if not vehicle.is_available:
        raise HTTPException(status_code=409, detail="Vehicle is not available for booking")

    if _check_overlap(db, vehicle.id, payload.start_date, payload.end_date):
        raise HTTPException(
            status_code=409,
            detail="Vehicle already booked for part or all of the requested dates",
        )

    total_cost = _calculate_cost(vehicle, payload.start_date, payload.end_date)

    booking = models.Booking(
        user_id=current_user.id,
        vehicle_id=vehicle.id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        total_cost=total_cost,
        status=models.BookingStatus.CONFIRMED,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/my", response_model=List[schemas.BookingOut])
def my_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Booking)
        .filter(models.Booking.user_id == current_user.id)
        .order_by(models.Booking.created_at.desc())
        .all()
    )


@router.get("/{booking_id}", response_model=schemas.BookingOut)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to view this booking")
    return booking


@router.patch("/{booking_id}/cancel", response_model=schemas.BookingOut)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to cancel this booking")
    if booking.status == models.BookingStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Booking is already cancelled")
    if booking.status == models.BookingStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Cannot cancel a completed booking")

    booking.status = models.BookingStatus.CANCELLED
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/", response_model=List[schemas.BookingOut])
def all_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Admin only — view all bookings."""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    return db.query(models.Booking).order_by(models.Booking.created_at.desc()).all()
