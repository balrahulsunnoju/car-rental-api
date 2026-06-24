# Car Rental API

A production-grade REST API for vehicle listings and end-to-end booking workflows, built with **FastAPI** and **PostgreSQL**.

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | FastAPI (async) |
| Database | PostgreSQL via SQLAlchemy ORM |
| Authentication | JWT (python-jose + passlib bcrypt) |
| Validation | Pydantic v2 |
| Testing | PyTest + HTTPX TestClient |

## Features

- **Vehicle listings** — browse, filter by category, availability, and daily rate
- **Booking engine** — date overlap detection, automatic cost calculation, status lifecycle (pending → confirmed → cancelled → completed)
- **JWT auth** — register, login, token-protected routes
- **Role-based access** — admin-only routes for vehicle management and full booking history
- **Input validation** — Pydantic schemas on every request/response
- **100% test coverage** — unit and integration tests with isolated SQLite test DB

## Project Structure

```
car-rental-api/
├── app/
│   ├── core/
│   │   ├── config.py        # Pydantic settings from .env
│   │   └── security.py      # JWT creation, password hashing, auth dependency
│   ├── db/
│   │   └── session.py       # SQLAlchemy engine, session, Base
│   ├── models/
│   │   └── __init__.py      # User, Vehicle, Booking ORM models
│   ├── schemas/
│   │   └── __init__.py      # Pydantic request/response schemas
│   ├── routers/
│   │   ├── auth.py          # POST /api/auth/register, /login
│   │   ├── vehicles.py      # GET/POST/PATCH/DELETE /api/vehicles
│   │   └── bookings.py      # GET/POST/PATCH /api/bookings
│   └── main.py              # App entry point, middleware, router registration
├── tests/
│   ├── conftest.py          # Test DB setup, TestClient fixture
│   ├── test_auth.py         # Auth endpoint tests
│   └── test_vehicles_bookings.py
├── requirements.txt
├── .env.example
└── README.md
```

## Running Locally

### 1. Clone and install dependencies

```bash
git clone https://github.com/balrahulsunnoju/car-rental-api.git
cd car-rental-api
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set up PostgreSQL

```bash
# Create the database (PostgreSQL must be running)
createdb car_rental
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env and set your DATABASE_URL and SECRET_KEY
```

`.env` example:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/car_rental
SECRET_KEY=change-this-to-a-long-random-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 4. Run the server

```bash
uvicorn app.main:app --reload
```

API is live at `http://localhost:8000`
Interactive docs at `http://localhost:8000/docs`

## API Endpoints

### Auth
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/register` | None | Register a new user |
| POST | `/api/auth/login` | None | Login, returns JWT token |

### Vehicles
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/api/vehicles/` | None | List vehicles (filterable) |
| GET | `/api/vehicles/{id}` | None | Get single vehicle |
| POST | `/api/vehicles/` | Admin | Add a new vehicle |
| PATCH | `/api/vehicles/{id}` | Admin | Update vehicle details |
| DELETE | `/api/vehicles/{id}` | Admin | Remove a vehicle |

### Bookings
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/bookings/` | User | Create a booking |
| GET | `/api/bookings/my` | User | View my bookings |
| GET | `/api/bookings/{id}` | User | Get booking detail |
| PATCH | `/api/bookings/{id}/cancel` | User | Cancel a booking |
| GET | `/api/bookings/` | Admin | View all bookings |

## Running Tests

```bash
pytest tests/ -v
```

Tests use an isolated **SQLite** in-memory database — no PostgreSQL required to run the test suite.

## Key Design Decisions

- **Overlap detection** — before confirming a booking, the API queries for any existing confirmed/pending bookings that overlap the requested date window, preventing double-bookings at the database query level
- **Cost calculation** — total cost is computed at booking creation time (`days × daily_rate`) and stored, so price changes to the vehicle don't affect existing bookings
- **Admin RBAC** — `is_admin` flag on the User model gates vehicle management and full booking visibility; enforced via FastAPI dependency injection
- **Pydantic v2 schemas** — all request bodies and responses are validated with strict schemas; `model_dump(exclude_unset=True)` used on PATCH routes to support partial updates
