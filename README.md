# OG UTILITIES – Electricity & Gas Distribution Management Portal

**Tagline:** *Powering Your Energy. Simplifying Your Life.*

OG UTILITIES is a production-quality Electricity and Natural Gas Distribution Management Portal built with **Streamlit** (Frontend), **FastAPI** (REST API Backend), **PyJWT** (JWT Authentication), **Argon2 / pwdlib** (Password Hashing), and **MySQL** (SQLAlchemy ORM).

---

## Architecture Overview

- **Frontend (`frontend/`)**: Enterprise dark-navy & electric-blue/energy-green Streamlit UI with custom CSS, custom emblem logo, enhanced glassmorphic inputs, client-side validation, and JWT session state management. Communicates exclusively with FastAPI over HTTP.
- **Backend (`backend/`)**: Modular FastAPI REST API with Pydantic v2 validation, Argon2 password hashing, PyJWT Bearer tokens, SQLAlchemy ORM (`users` table), centralized exception handling, and structured logging.
- **Database**: MySQL (`mysql+pymysql://...`) with automatic schema initialization on backend startup.

---

## Prerequisites

- **Python 3.12**
- **MySQL Server 8.x** running locally or remotely

---

## Setup Instructions

### 1. Create & Activate Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure MySQL Database

Create the `og_utilities` database in MySQL:

```sql
CREATE DATABASE IF NOT EXISTS og_utilities CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and update your MySQL credentials and JWT secret key:

```ini
DATABASE_URL="mysql+pymysql://root:your_mysql_password@localhost:3306/og_utilities"
JWT_SECRET_KEY="replace-with-a-strong-random-secret-key-min-32-chars"
JWT_ALGORITHM="HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
BACKEND_API_URL="http://127.0.0.1:8000"
```

---

## Running the Application

Open **two terminals** with `.venv` activated:

### Terminal 1 — Start FastAPI Backend

```powershell
python -m uvicorn backend.main:app --reload
```

- **API Base URL:** `http://127.0.0.1:8000`
- **Swagger UI Docs:** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/health`

### Terminal 2 — Start Streamlit Frontend

```powershell
streamlit run frontend/app.py
```

- **Portal URL:** `http://localhost:8501`

---

## Running Automated Tests

Run the FastAPI authentication & JWT authorization test suite:

```powershell
pytest -v
```


# Test Login #

user1:
sairam.y@gmail.com
Test@1234