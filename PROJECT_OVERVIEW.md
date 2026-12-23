# OG UTILITIES — Project Overview & Technical Architecture

**OG UTILITIES** is a full-stack Smart Electricity & Natural Gas Distribution Management Portal built with a **FastAPI** REST backend, **MySQL** database, and **Streamlit** frontend.

---

## 1. Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Language & Runtime** | Python 3.12 |
| **Backend Framework** | FastAPI (`>=0.115.0`), Uvicorn (`>=0.32.0`) |
| **Validation & Config** | Pydantic v2 (`pydantic[email]>=2.10.0`), `pydantic-settings>=2.7.0`, `python-dotenv>=1.0.1` |
| **Database & ORM** | MySQL 8.0+, SQLAlchemy 2.0 (`>=2.0.36`), PyMySQL (`>=1.1.1`), `cryptography>=44.0.0` |
| **Authentication & Security** | JWT via PyJWT (`>=2.10.0`, HS256), Argon2 password hashing via `pwdlib[argon2]>=0.2.1` |
| **Frontend UI** | Streamlit (`1.68.0`), Custom CSS (`frontend/styles/main.css`), Requests (`>=2.32.0`), Pillow (`>=11.0.0`) |
| **Testing** | Pytest (`>=8.3.0`), FastAPI `TestClient` (`httpx>=0.28.0`) with isolated in-memory SQLite |

---

## 2. Project Architecture

```text
ENERGY-UTILITIES/
├── backend/
│   ├── main.py                       # FastAPI app, CORS, request logging, exception handlers, router registration
│   ├── config.py                     # Centralized Settings loaded from .env
│   ├── database.py                   # SQLAlchemy engine, MySQL auto-init, default plan seeding
│   ├── core/
│   │   ├── security.py               # Argon2 hashing & JWT encode/decode
│   │   ├── dependencies.py           # get_current_user Bearer JWT dependency
│   │   └── logging_config.py         # Logging setup
│   ├── models/
│   │   ├── user.py                   # User ORM model (users table)
│   │   └── plan.py                   # UtilityPlan & UserPlanSubscription ORM models
│   ├── schemas/
│   │   ├── auth_schema.py            # Register, Login, Profile Pydantic schemas
│   │   └── plan_schema.py            # Plans & Subscriptions Pydantic schemas
│   ├── services/
│   │   ├── auth_service.py           # Unique OG-XXXXXX ID generation, registration, authentication
│   │   └── plan_service.py           # Plan catalog queries & transactional subscription logic
│   ├── routers/
│   │   ├── auth_router.py            # /api/v1/auth/* endpoints
│   │   └── plan_router.py            # /api/plans and /api/my-plans endpoints
│   └── sql/
│       └── plans_schema_and_seed.sql # MySQL DDL & sample plans seed script
├── frontend/
│   ├── app.py                        # Streamlit entry point & page router
│   ├── config.py                     # Frontend config & asset paths
│   ├── styles/main.css               # Dark navy + electric blue/green glassmorphism theme
│   ├── components/
│   │   ├── header.py                 # Top navigation bar (Home, Plans, Usage, Rewards, Profile chip)
│   │   ├── footer.py                 # Portal footer
│   │   └── ui_components.py          # Theme loader, banners, password strength meter, validators
│   ├── pages/
│   │   ├── login.py                  # Login screen (email or 10-digit mobile)
│   │   ├── register.py               # Registration screen with live password policy meter
│   │   ├── dashboard.py              # Compact hero banner + dynamic PLAN INFORMATION section
│   │   ├── plans.py                  # Electricity & Natural Gas plan selection & subscription
│   │   ├── profile.py                # Verified Account Profile + Logout
│   │   └── coming_soon.py            # Placeholder screen for Usage and Rewards
│   └── services/
│       ├── auth_service.py           # Auth HTTP client
│       └── plan_service.py           # Plans & Subscriptions HTTP client
└── tests/
    ├── test_auth_api.py              # 17 auth & JWT tests
    └── test_plans_api.py             # 10 plans & subscription tests
```

---

## 3. Database Design (MySQL)

1. **`users`** (`backend/models/user.py`)
   - `user_id` (`VARCHAR(20)`, Primary Key): Generated with a unique 6-digit random number in `OG-XXXXXX` format (e.g., `OG-255096`).
   - `full_name`, `email` (Unique), `mobile_number` (Unique), `password_hash` (Argon2), `is_active`, `created_at`, `updated_at`.
2. **`utility_plans`** (`backend/models/plan.py`)
   - Stores master Electricity (`kWh`) and Natural Gas (`CCF`) plans (`plan_code`, `plan_name`, `utility_type`, `description`, `rate_amount`, `rate_currency`, `rate_unit`, `contract_duration_months`, `is_active`).
   - Seeded with 6 active plans (3 Electricity, 3 Natural Gas).
3. **`user_plan_subscriptions`** (`backend/models/plan.py`)
   - Links `users.user_id` and `utility_plans.id` with `status` (`ACTIVE`, `CANCELLED`, `EXPIRED`), `start_date`, `end_date`, `opted_at`, `cancelled_at`.
   - Enforces at most one `ACTIVE` subscription per `(user_id, utility_type)` while preserving historical records.

---

## 4. Implemented Features & API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /api/v1/auth/register` — Validates name, email, 10-digit Indian mobile number, and password policy; enforces email/mobile uniqueness (`409 Conflict`); generates unique `OG-XXXXXX` `user_id`.
- `POST /api/v1/auth/login` — Authenticates by email or mobile number and issues a signed JWT Bearer token.
- `GET /api/v1/auth/me` — JWT-protected endpoint returning the authenticated user's profile.

### Utility Plans & Subscriptions (`/api`)
- `GET /api/plans` — Returns active plans, with optional `?utility_type=ELECTRICITY|NATURAL_GAS` filtering.
- `GET /api/plans/{plan_id}` — Returns active plan details; rejects inactive (`400`) or missing (`404`) plans.
- `GET /api/my-plans` — JWT-protected; returns `has_plans` and the authenticated user's `ACTIVE` subscriptions joined with plan details.
- `POST /api/my-plans` — JWT-protected; accepts `{"plan_ids": [...]}` and creates subscriptions in a MySQL transaction (rolling back all inserts on invalid, inactive, or duplicate-category plans).

### Frontend Portal (`http://localhost:8501`)
- **Login & Registration**: Form validation, live password strength indicator, and status banners.
- **Dashboard**: Compact hero banner with `Account #OG-XXXXXX`, empty state (*"You don't have any active utility plans yet."* + **Explore Available Plans** button) when `has_plans` is `false`, or dynamic Electricity/Natural Gas cards when `has_plans` is `true`.
- **Plans Page**: Dynamic Electricity (`⚡`) and Natural Gas (`🔥`) plan cards, category selection indicators, summary bar, and atomic subscription with automatic redirect to Dashboard.
- **Header Navigation**: Colored menu chips (**Home**, **⚡ Plans**, **📊 Usage**, **🎁 Rewards**) and a **👤 User Name** profile chip.
- **Profile Page**: Displays verified account details (`Account #OG-XXXXXX`, name, email, mobile, member since, JWT status) and **Logout**.
- **Usage & Rewards**: Centered coming-soon placeholder pages.

---

## 5. End-to-End Project Flow (Frontend & Backend Step-by-Step)

### Step 1: Application Startup
- **Backend (`backend/main.py`)**: On startup, the FastAPI `lifespan` handler runs `init_db()` (`backend/database.py`), which creates the MySQL database if missing, creates/verifies `users`, `utility_plans`, and `user_plan_subscriptions` tables, and seeds the 6 default plans if `utility_plans` is empty.
- **Frontend (`frontend/app.py`)**: Initializes `st.session_state` (`current_page="login"`, `access_token=None`, `user=None`, `is_authenticated=False`), injects the custom theme CSS (`frontend/styles/main.css`), and renders the Login screen.

---

### Step 2: User Registration Flow
1. **Frontend (`frontend/pages/register.py`)**:
   - User enters **Full Name**, **Email Address**, **10-digit Mobile Number**, **Password** (checked live by `render_password_strength`), and **Confirm Password**.
   - On **Create Account**, frontend validators (`validate_full_name`, `validate_email`, `validate_mobile_number`, `validate_password_policy`, and password match) run first.
   - If valid, `register_user()` (`frontend/services/auth_service.py`) sends `POST /api/v1/auth/register`.
2. **Backend (`backend/routers/auth_router.py` → `backend/services/auth_service.py`)**:
   - `RegisterRequest` (`backend/schemas/auth_schema.py`) normalizes email to lowercase and validates all fields.
   - `register_user()` checks `users` for an existing `email` or `mobile_number`; if found, returns `409 Conflict`.
   - `generate_unique_user_id()` generates a unique 6-digit ID in `OG-XXXXXX` format using `secrets.randbelow`.
   - `hash_password()` hashes the password with Argon2 (`backend/core/security.py`).
   - Saves the new `User` row in MySQL and returns `201 Created` with `user_id`, `full_name`, and `email` (never returning `password_hash`).
3. **Frontend**: Sets `registration_success=True`, displays a success banner, and offers **Proceed to Login →**.

---

### Step 3: User Login Flow
1. **Frontend (`frontend/pages/login.py`)**:
   - User enters **Email Address or 10-digit Mobile Number** and **Password**.
   - `validate_login_identifier()` validates format, then `login_user()` (`frontend/services/auth_service.py`) sends `POST /api/v1/auth/login`.
2. **Backend (`backend/routers/auth_router.py` → `backend/services/auth_service.py`)**:
   - `authenticate_user()` detects whether `username` is a mobile number or email, queries `users`, verifies the Argon2 hash with `verify_password()`, and checks `user.is_active` (`403 Forbidden` if inactive, `401 Unauthorized` if invalid credentials).
   - `create_access_token(user_id=user.user_id)` generates a signed HS256 JWT with `sub` (`OG-XXXXXX`), `iat`, `exp`, and `type="access"`.
   - Returns `200 OK` with `access_token`, `token_type="bearer"`, and user summary.
3. **Frontend**: Stores `access_token` and `user` in `st.session_state`, sets `is_authenticated=True`, switches `current_page="dashboard"`, and calls `st.rerun()`.

---

### Step 4: Dashboard Landing Flow
1. **Frontend Auth Guard (`frontend/pages/dashboard.py`)**:
   - Checks `st.session_state.access_token`. If missing, clears session and redirects to Login.
   - Calls `get_current_profile(access_token)` → `GET /api/v1/auth/me` with `Authorization: Bearer <JWT>`.
2. **Backend JWT Verification (`backend/core/dependencies.py`)**:
   - `get_current_user()` decodes the JWT (`decode_access_token`), extracts `sub` (`user_id`), queries `users`, and verifies `is_active`. Returns `401` on invalid/expired tokens.
3. **Frontend Plan Lookup (`frontend/pages/dashboard.py` → `frontend/services/plan_service.py`)**:
   - Renders the header (`Home`, `⚡ Plans`, `📊 Usage`, `🎁 Rewards`, and `👤 <User Name>` profile chip) and compact hero banner with `Account #OG-XXXXXX`.
   - Calls `get_my_plans(access_token)` → `GET /api/my-plans`.
4. **Backend Active Subscriptions (`backend/routers/plan_router.py` → `backend/services/plan_service.py`)**:
   - `get_user_active_plans()` queries `user_plan_subscriptions` joined with `utility_plans` where `user_id == current_user.user_id` and `status == "ACTIVE"`.
   - Returns `{"success": true, "has_plans": false, "plans": []}` if none exist, or `has_plans: true` with active plan details.
5. **Frontend Render**:
   - **If `has_plans` is `false`**: Displays *"You don't have any active utility plans yet."* and the **Explore Available Plans →** button (no empty plan cards).
   - **If `has_plans` is `true`**: Dynamically renders only the subscribed Electricity and/or Natural Gas card(s) with rate, unit, status, and contract end date.

---

### Step 5: Exploring & Subscribing to Plans Flow
1. **Navigation**: Clicking **Explore Available Plans →** or **⚡ Plans** in the header sets `current_page="plans"` (`frontend/pages/plans.py`).
2. **Loading Catalog (`GET /api/plans` & `GET /api/my-plans`)**:
   - Backend `get_active_plans()` returns all `is_active=True` plans from `utility_plans`, split by the frontend into **Electricity Plans** (`⚡`) and **Natural Gas Plans** (`🔥`).
   - Any category where the user already has an `ACTIVE` plan is marked with an info banner and disabled from duplicate selection.
3. **Selection & Subscribe**:
   - User selects one Electricity plan, one Natural Gas plan, or both. The **Subscribe to Selected Plan(s)** button stays disabled until at least one plan is selected.
   - On click, `subscribe_to_plans(access_token, plan_ids)` sends `POST /api/my-plans` with `{"plan_ids": [...]}` and the JWT header.
4. **Backend Transaction (`backend/services/plan_service.py`)**:
   - `subscribe_user_to_plans()` derives `user_id` strictly from the JWT (`current_user.user_id`), validates that all `plan_ids` exist and are `is_active=True`, ensures at most one plan per utility category in the request, and checks existing `ACTIVE` subscriptions (`409 Conflict` on duplicate category).
   - Inserts `UserPlanSubscription` rows (`start_date=today`, `end_date` computed from `contract_duration_months`) inside a single database transaction; rolls back all inserts if any validation or DB error occurs.
5. **Frontend Redirect**: Clears temporary selection state, stores a success message in `st.session_state.dashboard_notice`, sets `current_page="dashboard"`, and calls `st.rerun()`, immediately refreshing the Dashboard with the newly subscribed plan card(s).

---

### Step 6: Profile, Logout, Usage & Rewards Flow
- **Profile & Logout (`frontend/pages/profile.py`)**: Tapping the **👤 User Name** chip in the header opens the Profile page, which verifies the JWT via `/api/v1/auth/me` and displays `Account #OG-XXXXXX`, Full Name, Email, Mobile Number, Member Since, JWT status, **← Back to Dashboard**, and **⏻ Logout** (which clears `st.session_state` and redirects to Login).
- **Usage & Rewards (`frontend/pages/coming_soon.py`)**: Clicking **📊 Usage** or **🎁 Rewards** opens a dedicated page displaying a centered `Usage coming soon...` or `Rewards coming soon...` message without Dashboard plan cards.

---

## 6. Running & Testing

### Start Backend & Frontend
```powershell
.venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000
.venv\Scripts\streamlit.exe run frontend\app.py --server.port 8501
```

### Run Automated Tests
```powershell
.venv\Scripts\python.exe -m pytest -v
```
All **27 tests** across `tests/test_auth_api.py` and `tests/test_plans_api.py` cover registration, duplicate email/mobile rejection, login, JWT validation/expiration, plan filtering, single/dual category subscriptions, duplicate active plan rejection, transaction rollback, and user isolation.
