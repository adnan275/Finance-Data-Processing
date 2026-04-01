# Finance Data Processing & Access Control Backend

A backend API for a finance dashboard system featuring role-based access control, financial records management, and dashboard analytics. Built as an internship assignment for **Zorvyn FinTech Pvt. Ltd.**.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Framework | FastAPI |
| ORM | SQLAlchemy 2.x |
| Database | SQLite (file-based) |
| Auth | JWT via `python-jose` |
| Passwords | bcrypt via `passlib` |
| Validation | Pydantic v2 |

---

## Project Structure

```
Zorvyn/
├── app/
│   ├── main.py              # FastAPI app entry point, lifespan, error handlers
│   ├── config.py            # Settings loaded from .env
│   ├── database.py          # SQLAlchemy engine, session factory, Base, get_db
│   ├── models/
│   │   ├── user.py          # User model + Role enum (viewer / analyst / admin)
│   │   └── record.py        # FinancialRecord model with soft delete
│   ├── schemas/
│   │   ├── user.py          # Pydantic schemas: register, login, update, response
│   │   └── record.py        # Pydantic schemas: create, update, response + validators
│   ├── routers/
│   │   ├── auth.py          # POST /auth/register, POST /auth/login
│   │   ├── users.py         # GET/PATCH/DELETE /users (admin) + GET /users/me
│   │   ├── records.py       # Full CRUD on /records with filters + pagination
│   │   └── dashboard.py     # GET /dashboard/* summary endpoints
│   ├── services/
│   │   ├── auth_service.py  # JWT encode/decode, bcrypt hashing
│   │   └── record_service.py# Pure aggregation functions (no DB coupling)
│   └── dependencies/
│       └── auth.py          # get_current_user + require_roles() factory
├── seed.py                  # Demo data seeder
├── requirements.txt
├── .env.example
└── README.md
```

---

## Setup & Running

### 1. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env if you want to change the SECRET_KEY or token expiry
```

### 4. Seed demo data

```bash
python seed.py
```

This creates 3 demo users and 20 financial records spanning 3 months.

### 5. Run the server

```bash
uvicorn app.main:app --reload
```

API is now live at **http://127.0.0.1:8000**  
Interactive Swagger docs: **http://127.0.0.1:8000/docs**

---

## Demo Credentials

All passwords: `demo1234`

| Email | Role | Can do |
|---|---|---|
| `viewer@demo.com` | viewer | Read records, view dashboards |
| `analyst@demo.com` | analyst | Read records, view dashboards |
| `admin@demo.com` | admin | Everything + create/update/delete records and users |

---

## API Reference

### Auth

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/auth/register` | Register a new user | None |
| POST | `/auth/login` | Login, receive JWT token | None |

### Users

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/users` | List all users | admin |
| GET | `/users/me` | Get current user profile | any |
| GET | `/users/{id}` | Get user by ID | admin |
| PATCH | `/users/{id}` | Update name / role / status | admin |
| DELETE | `/users/{id}` | Deactivate a user | admin |

### Financial Records

| Method | Endpoint | Description | Role |
|---|---|---|---|
| POST | `/records` | Create a record | admin |
| GET | `/records` | List records (filtered + paginated) | viewer+ |
| GET | `/records/{id}` | Get single record | viewer+ |
| PATCH | `/records/{id}` | Update a record | admin |
| DELETE | `/records/{id}` | Soft-delete a record | admin |

**Available query params for `GET /records`:**

| Param | Type | Description |
|---|---|---|
| `type` | `income` \| `expense` | Filter by record type |
| `category` | string | Case-insensitive partial match |
| `date_from` | date (YYYY-MM-DD) | Records on or after this date |
| `date_to` | date (YYYY-MM-DD) | Records on or before this date |
| `page` | int (≥1) | Page number (default: 1) |
| `page_size` | int (1–100) | Records per page (default: 20) |

### Dashboard

| Method | Endpoint | Description | Role |
|---|---|---|---|
| GET | `/dashboard/summary` | Total income, expenses, net balance, count | viewer+ |
| GET | `/dashboard/by-category` | Income & expense per category | viewer+ |
| GET | `/dashboard/trends` | Monthly income/expense breakdown | viewer+ |
| GET | `/dashboard/recent` | N most recent records (`?limit=10`) | viewer+ |

---

## Access Control

Role enforcement is implemented as a FastAPI dependency (`require_roles()`) that:
1. Extracts the `Authorization: Bearer <token>` header
2. Decodes and validates the JWT
3. Loads the user from the database and checks `is_active`
4. Raises `403 Forbidden` if the user's role is not in the allowed set

```python
# Example usage in a router
@router.post("/records", dependencies=[Depends(require_roles(Role.admin))])
```

---

## Data Models & Database Schema

The application uses **SQLite** as its persistence layer. The database file (`finance.db`) is automatically generated in the project root upon the first run by SQLAlchemy. 

Here is the Entity-Relationship (ER) diagram for the system:

```mermaid
erDiagram
    users {
        int id PK
        string full_name
        string email UK
        string hashed_password
        enum role "viewer, analyst, admin"
        boolean is_active
    }
    financial_records {
        int id PK
        float amount
        enum type "income, expense"
        string category
        date date
        string notes
        int created_by FK
        boolean is_deleted
    }
    
    users ||--o{ financial_records : "creates"
```

### User

| Field | Type | Notes |
|---|---|---|
| `id` | int | Primary key |
| `full_name` | string | |
| `email` | string | Unique |
| `hashed_password` | string | bcrypt |
| `role` | enum | `viewer` / `analyst` / `admin` |
| `is_active` | bool | Set to `false` to deactivate |

### FinancialRecord

| Field | Type | Notes |
|---|---|---|
| `id` | int | Primary key |
| `amount` | float | Must be > 0 |
| `type` | enum | `income` / `expense` |
| `category` | string | e.g. Salary, Rent |
| `date` | date | ISO format |
| `notes` | string | Optional |
| `created_by` | int | FK → users.id |
| `is_deleted` | bool | Soft delete flag |

---

## Design Decisions & Assumptions

1. **SQLite** was chosen for zero-setup portability. Swapping to PostgreSQL requires only changing `DATABASE_URL` in `.env` (no code changes needed — SQLAlchemy handles the abstraction).

2. **Soft delete** on financial records ensures audit trails are preserved. Deleted records are hidden from all read endpoints but remain in the database.

3. **Role in JWT payload** — the role is embedded in the token for stateless access control. Token expiry defaults to 60 minutes (configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`).

4. **Registration allows role selection** for convenience in this assessment context. In a production system, registration would always default to `viewer` and role elevation would require admin action.

5. **Analyst vs. Viewer** — both currently have identical read permissions. The distinction is preserved in the role model to allow future differentiation (e.g., analysts could access raw export endpoints) without a schema migration.

6. **Aggregation is done in Python** (not SQL GROUP BY) to keep the service logic readable and testable in isolation. For large datasets, this would be replaced with database-level aggregation.

---

## Optional Enhancements Included

- ✅ JWT authentication
- ✅ Pagination (`page` + `page_size` query params on `/records`)
- ✅ Soft delete on records
- ✅ Search / filtering (type, category, date range)
- ✅ Auto-generated API documentation (Swagger UI at `/docs`, ReDoc at `/redoc`)
- ✅ Custom validation error responses (clean 422 format)
