# 📘 Phase 9 — Production FastAPI (Deep Dive)

> **Duration:** Day 12–13  
> **Goal:** Master Docker, deployment, production patterns  
> **Why it matters:** Companies need engineers who can ship, not just code

---

## 1. Production Stack (2026 Standard)

| Tool | Purpose |
|---|---|
| FastAPI | Web framework |
| Pydantic v2 | Validation |
| SQLAlchemy 2.0 | ORM |
| Alembic | Database migrations |
| PostgreSQL | Database |
| pwdlib | Password hashing |
| python-jose | JWT |
| pydantic-settings | Configuration |
| Uvicorn | ASGI server |
| Docker | Containerization |
| pytest | Testing |

---

## 2. Project Structure (Production)

```
app/
├── main.py                 ← FastAPI app entry
├── core/
│   ├── config.py           ← Settings (env vars)
│   ├── database.py         ← Engine, session
│   └── security.py         ← Hash, JWT utils
├── models/                 ← SQLAlchemy models
│   ├── __init__.py
│   └── user.py
├── schemas/                ← Pydantic schemas
│   ├── __init__.py
│   └── user.py
├── repositories/           ← Database access
│   └── user_repo.py
├── services/               ← Business logic
│   └── user_service.py
├── routers/                ← API routes
│   ├── __init__.py
│   └── users.py
├── dependencies.py         ← get_db, get_current_user
├── alembic/                ← Migrations
├── alembic.ini
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env
└── tests/
    └── test_users.py
```

---

## 3. Configuration with pydantic-settings

```python
# core/config.py
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env")

    DATABASE_URL: str
    SECRET_KEY: str
    DEBUG: bool = False
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]

settings = Settings()
```

```env
# .env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/mydb
SECRET_KEY=change-me-in-production
DEBUG=false
```

---

## 4. Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install dependencies first (Docker cache layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Run with Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build & Run

```bash
docker build -t myapi .
docker run -p 8000:8000 myapi
```

---

## 5. Docker Compose

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file: .env
    depends_on:
      - postgres
    restart: always

  postgres:
    image: postgres:17
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: mydb
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

```bash
docker compose up -d
docker compose down
docker compose logs -f api
```

---

## 6. Alembic Migrations

```bash
pip install alembic
alembic init alembic
```

Edit `alembic/env.py` to import your `Base` and `DATABASE_URL`.

```bash
# Create migration
alembic revision --autogenerate -m "create users table"

# Apply
alembic upgrade head

# Rollback
alembic downgrade -1

# Check current version
alembic current
```

**Never use `Base.metadata.create_all()` in production. Always use Alembic.**

---

## 7. Logging (Production)

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)

# Usage
logger.info("User created", extra={"user_id": 1})
logger.warning("Rate limit approaching")
logger.error("Database connection failed")
```

**Never use `print()` in production. Always use `logging`.**

---

## 8. Error Handling (Global)

```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
```

---

## 9. Running in Production

```bash
# Development
uvicorn app.main:app --reload

# Production (single process)
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Production (multi-process with Gunicorn)
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

Workers = number of CPU cores × 2 + 1

---

## 10. requirements.txt

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlalchemy[asyncio]==2.0.35
asyncpg==0.29.0
alembic==1.13.0
pydantic-settings==2.5.0
python-jose[cryptography]==3.3.0
pwdlib[argon2]==0.2.0
httpx==0.27.0
python-multipart==0.0.9
pytest==8.3.0
```

---

## 🧠 Interview Questions — Production

| # | Question | Key Answer |
|---|---|---|
| 1 | Why Docker? | Consistent environments, easy deployment, isolation |
| 2 | Dockerfile layers? | Each instruction = layer. Order for cache efficiency |
| 3 | Why Alembic over create_all? | Version-controlled, reversible, team-friendly |
| 4 | Gunicorn + Uvicorn? | Gunicorn manages workers, Uvicorn handles async |
| 5 | Environment variables? | Never hardcode secrets. Use `.env` + pydantic-settings |
| 6 | Health check? | `/health` endpoint for K8s/load balancers |
| 7 | Logging vs print? | Logging is structured, leveled, configurable |
| 8 | Docker Compose? | Multi-container orchestration (API + DB + Redis) |
| 9 | How many workers? | CPU cores × 2 + 1 |
| 10 | CORS in production? | Restrict to specific origins, not `*` |

---

## 🔗 What's Next?

→ [Phase 10: Blog API Project](../10_Blog_API_Project/README.md)
