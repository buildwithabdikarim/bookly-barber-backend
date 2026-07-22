# Bookly Barber Backend

FastAPI backend for Bookly Barber — appointment booking for barbers in Somalia.

## Stack

- Python / FastAPI
- PostgreSQL / SQLAlchemy / Alembic
- Pydantic Settings
- JWT auth (in progress)

## Setup

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
cp .env.example .env            # then edit DATABASE_URL and SECRET_KEY
```

Create the database, then run migrations:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

- API health: http://127.0.0.1:8000/health
- Docs: http://127.0.0.1:8000/docs

## Notes

- Never commit `.env` (secrets stay local)
- Copy `.env.example` for required variables
