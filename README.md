# finance_backend

Backend for a Finance Dashboard built with Django and Django REST Framework (DRF).  
This repository implements backend-only APIs (no frontend UI) for user management, financial records, and dashboard analytics with role-based access control.

---

## Project Overview

- Provides REST APIs to manage users (with roles), create and read financial records, and compute dashboard analytics (totals and category breakdowns).
- Backend-only: interact via DRF browsable API, curl, or Postman.
- Clear role-based access control:
  - `viewer` — dashboard summary only
  - `analyst` — read-only access to records + dashboard
  - `admin` — full management rights

---

## Tech Stack

- Python, Django
- Django REST Framework
- SQLite (default development DB)

---

## Features

- Custom `User` model with `role` (viewer | analyst | admin)
- FinancialRecord model: `user`, `amount`, `type`, `category`, `date`, `notes`, `created_at`
- Full CRUD for records (role-restricted)
- Dashboard analytics (summary and category breakdown)
- Filtering on records and dashboard endpoints
- Service layer for aggregation & clean view code
- Role-based DRF permissions applied per-view

---

## User Roles & Permissions

- Viewer
  - Can access dashboard summary only (`GET /api/dashboard/summary/`).
  - Cannot list or access records or users.

- Analyst
  - Can list and retrieve financial records (`GET /api/records/`, `GET /api/records/{id}/`).
  - Can access dashboard endpoints (`/api/dashboard/*`).
  - Cannot create, update, or delete records or manage users.

- Admin
  - Full access:
    - Manage users (`POST /api/users/`, `GET /api/users/`).
    - Full CRUD on records (`POST/PUT/DELETE`).
    - View dashboards.

Notes:
- Django `superuser` and `is_staff=True` are treated as admin-level by permission checks for convenience.

---

## API Endpoints

Base prefix: `/api/`

### User APIs (admin only)
- `POST /api/users/` — create user
- `GET  /api/users/` — list users

### Records APIs
- `GET    /api/records/`       — list records (analyst + admin)
- `POST   /api/records/`       — create record (admin only)
- `GET    /api/records/{id}/`  — retrieve record (analyst + admin)
- `PUT    /api/records/{id}/`  — update record (admin only)
- `DELETE /api/records/{id}/`  — delete record (admin only)

Filtering (supported on list endpoints and dashboard queries):
- `?category=<value>` (exact match)
- `?type=<income|expense>` (exact match)
- `?date=<YYYY-MM-DD>` (exact match)

### Dashboard APIs
- `GET /api/dashboard/summary/` — returns `{ total_income, total_expense, net_balance }` (viewer, analyst, admin)
- `GET /api/dashboard/category-summary/` — returns category-wise totals (analyst, admin)

---

## Validation & Error Handling

- Validation rules:
  - `amount` must be > 0
  - `type` must be `income` or `expense`
- Error responses:
  - `400 Bad Request` — validation errors (body: `{ "error": <details> }`)
  - `403 Forbidden` — permission denied
  - `404 Not Found` — missing resource

---

## Authentication

- Uses Django session authentication (DRF SessionAuthentication + BasicAuthentication available for quick testing).
- Log in using the browsable API login at `/api/auth/login/` (project routing) or `/api-auth/login/` depending on configuration.
- After login, session cookies allow access to protected endpoints.
- No JWT or external auth packages included.

---

## Example Requests

Create User (Admin Only)
POST /api/users/
Content-Type: application/json

{
  "username": "analyst1",
  "email": "analyst1@example.com",
  "password": "securepassword123",
  "role": "analyst",
  "is_active": true
}

Create Financial Record (Admin Only)
POST /api/records/
Content-Type: application/json

{
  "user": 2,
  "amount": "1500.00",
  "type": "income",
  "category": "Salary",
  "date": "2024-03-01",
  "notes": "March salary"
}
Dashboard Summary Response
{
  "total_income": "10000.00",
  "total_expense": "4200.00",
  "net_balance": "5800.00"
}
Category Summary Response
[
  {
    "category": "Salary",
    "total_income": "10000.00",
    "total_expense": "0.00",
    "net": "10000.00"
  },
  {
    "category": "Office Supplies",
    "total_income": "0.00",
    "total_expense": "200.00",
    "net": "-200.00"
  }
]

## Setup Instructions

1. Clone Repository
git clone <repository-url>
cd finance_backend/finance_dashboard

2. Create & Activate Virtual Environment
python -m venv .venv

Activate:

macOS / Linux:
source .venv/bin/activate
Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

3. Install Dependencies
pip install -r requirements.txt

If requirements.txt is not available:

pip install django djangorestframework django-filter

4. Apply Migrations
python manage.py makemigrations
python manage.py migrate

5. Create Superuser
python manage.py createsuperuser

6. Run Development Server
python manage.py runserver

## Project Structure (apps)

- `users/`
  - `models.py` — custom `User` (extends `AbstractUser`) with `role`
  - `serializers.py` — user create/list serializers
  - `views.py` — admin-only user endpoints (list/create)
  - `permissions.py` — role permission classes

- `records/`
  - `models.py` — `FinancialRecord` model
  - `serializers.py` — validation and representation logic
  - `views.py` — `FinancialRecordViewSet` with filtering and role-based permissions
  - `permissions.py` — records permission classes
  - `services.py` — aggregation logic (summary, category summary)

- `dashboard/`
  - `services.py` — wrappers that call `records.services`
  - `views.py` — summary and category-summary endpoints

---

## Design Decisions (brief)

- Custom User model: required to attach `role` to the user and to centralize role checks while staying compatible with Django auth.
- Role-based permissions: implemented with focused DRF permission classes to make authorization explicit and reusable.
- Service layer: aggregation logic is in `records.services` to keep views thin, enable reuse, and facilitate unit testing.

---
