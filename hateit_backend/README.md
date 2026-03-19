# Hateit — Django + Oracle Backend

> **Stack:** Python 3.11 · Django 4.2 · Django REST Framework · Oracle DB · JWT Auth · Razorpay · Celery + Redis

---

## Project Structure

```
hateit_backend/
├── manage.py
├── requirements.txt
├── schema.sql                        # Oracle PL/SQL DDL (run once)
├── .env.example                      # Copy → .env and fill in values
└── hateit/
    ├── __init__.py                   # Celery app bootstrap
    ├── config/
    │   ├── settings.py
    │   ├── urls.py
    │   ├── celery.py
    │   └── wsgi.py
    └── apps/
        ├── accounts/                 # Auth (signup, login, JWT, profile)
        ├── voting/                   # Items, categories, vote casting
        ├── wallet/                   # Razorpay payments, wallet ledger
        └── leaderboard/              # Top 100, charity stats
```

---

## Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.11+ |
| Oracle DB | 12c R2 / 19c / 21c / XE 21c |
| Oracle Instant Client | 21.x |
| Redis | 6+ |
| Node (frontend) | 18+ |

---

## 1. Oracle Setup

### Install Oracle Instant Client
```bash
# macOS (Homebrew)
brew install instantclient-basiclite

# Ubuntu / Debian
sudo apt install libaio1
# Download basic + SDK from https://www.oracle.com/database/technologies/instant-client/downloads.html
sudo dpkg -i oracle-instantclient*.deb
echo /usr/lib/oracle/21/client64/lib | sudo tee /etc/ld.so.conf.d/oracle.conf
sudo ldconfig
```

### Create the schema
```sql
-- Connect as SYSDBA:
CREATE USER hateit IDENTIFIED BY hateit_pass;
GRANT CONNECT, RESOURCE, CREATE SESSION TO hateit;
GRANT UNLIMITED TABLESPACE TO hateit;
```

```bash
# Run the DDL as the hateit user:
sqlplus hateit/hateit_pass@localhost:1521/XEPDB1 @schema.sql
```

---

## 2. Python Environment

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## 3. Environment Variables

```bash
cp .env.example .env
# Edit .env with your Oracle DSN, Razorpay keys, Redis URL, etc.
```

---

## 4. Django Setup

```bash
# Apply Django migrations (creates any remaining tables, JWT blacklist, etc.)
python manage.py migrate

# Create a superuser for /admin
python manage.py createsuperuser

# Seed categories + sample items
python manage.py seed_data

# Run dev server
python manage.py runserver
```

---

## 5. Start Celery (async tasks)

```bash
# Worker
celery -A hateit worker -l info

# Beat scheduler (periodic tasks — nightly counter re-sync, weekly charity report)
celery -A hateit beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

---

## 6. API Reference

Base URL: `http://localhost:8000/api/v1/`
Interactive docs: `http://localhost:8000/api/docs/`

### Auth

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register/` | Sign up + auto-login | Public |
| POST | `/auth/login/` | Email + password → JWT tokens | Public |
| POST | `/auth/logout/` | Blacklist refresh token | Bearer |
| POST | `/auth/refresh/` | Get new access token | Public |
| GET/PATCH | `/auth/profile/` | View / update profile | Bearer |

**Register request:**
```json
{
  "email": "user@example.com",
  "username": "cooluser",
  "display_name": "Cool User",
  "phone": "9876543210",
  "password": "securepass123",
  "password2": "securepass123"
}
```

**Login response:**
```json
{
  "access":  "<JWT access token>",
  "refresh": "<JWT refresh token>",
  "user": { "id": 1, "email": "...", "username": "...", "total_charity_given": "0.00" }
}
```

---

### Voting

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/voting/categories/` | All 7 categories | Public |
| GET | `/voting/items/` | List items (filter, search, sort) | Public |
| POST | `/voting/items/` | Submit a new item | Bearer |
| GET | `/voting/items/<id>/` | Item detail | Public |
| POST | `/voting/cast/` | Cast hate or love vote | Bearer |
| GET | `/voting/my-votes/` | User's vote history | Bearer |

**Cast vote request:**
```json
{
  "item_id": 3,
  "vote_type": "hate",
  "vote_count": 5
}
```
Deducts ₹5 from wallet, updates counters atomically.

**Filter items:**
```
GET /voting/items/?category__slug=movies&ordering=-hate_count
GET /voting/items/?search=joker
```

---

### Wallet & Payments

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/wallet/` | Balance + charity summary | Bearer |
| GET | `/wallet/transactions/` | Ledger history | Bearer |
| POST | `/wallet/create-order/` | Create Razorpay order | Bearer |
| POST | `/wallet/verify-payment/` | Verify & credit wallet | Bearer |

**Add funds flow:**

1. **Create order:**
```json
POST /wallet/create-order/
{ "amount": 100, "method": "upi" }

→ { "razorpay_order_id": "order_xxx", "amount": "100.00", "key_id": "rzp_xxx", "currency": "INR" }
```

2. **Open Razorpay checkout** in frontend using `key_id` + `razorpay_order_id`

3. **Verify payment:**
```json
POST /wallet/verify-payment/
{
  "razorpay_order_id":   "order_xxx",
  "razorpay_payment_id": "pay_xxx",
  "razorpay_signature":  "<hmac-sha256>"
}

→ { "detail": "Payment verified. Wallet credited.", "balance": "150.00" }
```

---

### Leaderboard

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/leaderboard/top100/?type=hate` | Top 100 most hated | Public |
| GET | `/leaderboard/top100/?type=love` | Top 100 most loved | Public |
| GET | `/leaderboard/top100/?type=hate&category=movies` | Category-filtered | Public |
| GET | `/leaderboard/charity/` | Total charity + top donors | Public |
| GET | `/leaderboard/stats/` | Platform-wide stats | Public |

---

## 7. Oracle-specific Notes

- All table names are prefixed `HI_` (HateIt)
- Oracle uses `NUMBER(1)` for booleans (0/1) — Django handles this automatically
- Identity columns replace Django's default `BigAutoField` sequences
- `CLOB` used for JWT token storage (> 4000 chars)
- Two Oracle views (`HI_V_TOP100_HATED`, `HI_V_TOP100_LOVED`) are available for direct SQL reporting
- `updated_at` fields are maintained by `BEFORE UPDATE` triggers for consistency

---

## 8. Business Logic Summary

```
Vote cost:       ₹1 per vote
Charity split:   70% of every ₹1 → charity pool
Wallet default:  ₹50 starter balance on sign-up
Vote atomicity:  wallet debit + counter increment in one DB transaction
Fraud guard:     VoteLog immutable audit trail + HMAC payment verification
```

---

## 9. Deployment Checklist

- [ ] Set `DEBUG=False` and proper `SECRET_KEY` in `.env`
- [ ] Point `ORACLE_DSN` to production Oracle instance
- [ ] Set real Razorpay live keys (`rzp_live_...`)
- [ ] Configure `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`
- [ ] Run `python manage.py collectstatic`
- [ ] Serve with Gunicorn: `gunicorn hateit.config.wsgi:application`
- [ ] Set up Celery worker + beat as systemd services
- [ ] Enable SSL (required by Razorpay live mode)
