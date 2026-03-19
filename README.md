# Hateit Backend — Django + PostgreSQL

> Stack: Python 3.11 · Django 4.2 · Django REST Framework · PostgreSQL (Supabase) · JWT Auth · Razorpay · Celery + Redis

---

## Project Structure

```
hateit/
├── manage.py
├── requirements.txt
├── .env.example          ← copy to .env and fill in your values
├── .gitignore
└── hateit/
    ├── config/
    │   ├── settings.py   ← all configuration
    │   ├── urls.py       ← API routes
    │   ├── celery.py     ← background tasks
    │   └── wsgi.py
    └── apps/
        ├── accounts/     ← signup, login, JWT, profile
        ├── voting/       ← items, categories, vote casting
        ├── wallet/       ← Razorpay payments, wallet balance
        └── leaderboard/  ← top 100, charity stats
```

---

## Setup (step by step)

### 1. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Setup PostgreSQL on Supabase (free)
- Go to supabase.com → New project
- Copy the connection string from Settings → Database
- Fill in DB_* values in your .env

### 3. Create .env file
```bash
cp .env.example .env
# Edit .env with your values
```

### 4. Run migrations
```bash
python manage.py migrate
```

### 5. Create admin user
```bash
python manage.py createsuperuser
```

### 6. Seed sample data
```bash
python manage.py seed_data
```

### 7. Start server
```bash
python manage.py runserver
```

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| POST | /api/v1/auth/register/ | Sign up |
| POST | /api/v1/auth/login/ | Login → get JWT token |
| POST | /api/v1/auth/logout/ | Logout |
| GET | /api/v1/auth/profile/ | View profile |
| GET | /api/v1/voting/items/ | List all items |
| POST | /api/v1/voting/cast/ | Cast a vote |
| GET | /api/v1/wallet/ | Wallet balance |
| POST | /api/v1/wallet/create-order/ | Start payment |
| POST | /api/v1/wallet/verify-payment/ | Confirm payment |
| GET | /api/v1/leaderboard/top100/ | Top 100 list |
| GET | /api/v1/leaderboard/stats/ | Platform stats |

Interactive docs: http://localhost:8000/api/docs/
