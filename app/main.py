from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import Base, engine
from app.routers import auth, vehicles, bookings

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Car Rental API",
    description="REST API for vehicle listings and end-to-end booking workflows",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(vehicles.router)
app.include_router(bookings.router)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "Car Rental API"}
