# 📘 Phase 8 — Advanced FastAPI (Deep Dive)

> **Duration:** Day 10–12  
> **Goal:** Master async DB, background tasks, WebSockets, file uploads, external APIs, testing  
> **Why it matters:** These topics separate CRUD developers from production backend engineers

---

## 1. When to Use Async (Critical Rule)

```
✅ I/O Bound (use async)          ❌ CPU Bound (use sync def)
─────────────────────────          ─────────────────────────
Database queries                   Image processing
HTTP API calls                     ML inference
Redis cache                        Heavy computation
File I/O                           Video encoding
WebSocket                          Data crunching
```

> **Never block the event loop.** `time.sleep()` in `async def` = bad. `requests.get()` in `async def` = bad.

---

## 2. Async SQLAlchemy

```python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# Note: postgresql+asyncpg (not postgresql)
engine = create_async_engine("postgresql+asyncpg://user:pass@localhost/db")
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def get_db():
    async with SessionLocal() as session:
        yield session

@app.get("/users")
async def get_users(db = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()
```

---

## 3. Background Tasks

```
BAD:  Signup → Send Email (4s) → Return response
GOOD: Signup → Return response → Send Email (background)
```

```python
from fastapi import BackgroundTasks

def send_email(to: str, subject: str):
    # This runs after the response is sent
    time.sleep(3)
    print(f"Email sent to {to}: {subject}")

@app.post("/signup")
async def signup(user: UserCreate, bg: BackgroundTasks):
    # Save user...
    bg.add_task(send_email, user.email, "Welcome!")
    return {"message": "User created"}    # Returns immediately
```

---

## 4. File Upload

```python
from fastapi import UploadFile, File

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    
    # Save to disk
    with open(f"uploads/{file.filename}", "wb") as f:
        f.write(content)
    
    return {
        "filename": file.filename,
        "size": len(content),
        "content_type": file.content_type
    }
```

> For large files, read in chunks: `while chunk := await file.read(1024 * 1024):`

---

## 5. WebSockets

```
HTTP:      Request → Response → Connection Closed
WebSocket: Connect → Bidirectional messages → Close
```

```python
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws")
async def websocket_endpoint(socket: WebSocket):
    await socket.accept()
    try:
        while True:
            data = await socket.receive_text()
            await socket.send_text(f"Echo: {data}")
    except WebSocketDisconnect:
        print("Client disconnected")
```

Use cases: Chat, live notifications, multiplayer games, dashboards.

---

## 6. External API Calls (httpx)

```python
import httpx

@app.get("/github/{username}")
async def get_github_user(username: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.github.com/users/{username}")
        if response.status_code != 200:
            raise HTTPException(404, "GitHub user not found")
        return response.json()
```

> **Never use `requests` in async routes.** Use `httpx` — it supports async.

---

## 7. Redis Caching

```
Without cache: API → Database (200ms)
With cache:    API → Redis (5ms) → Cache miss? → Database → Save to Redis
```

```python
import redis.asyncio as redis

redis_client = redis.Redis(host="localhost", decode_responses=True)

@app.get("/users/{id}")
async def get_user(id: int):
    # Check cache first
    cached = await redis_client.get(f"user:{id}")
    if cached:
        return json.loads(cached)
    
    # Cache miss → fetch from DB
    user = await db.get(id)
    await redis_client.setex(f"user:{id}", 300, json.dumps(user))  # TTL 5min
    return user
```

---

## 8. Dependency Override (Testing)

```python
# Real dependency
def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

# Test override — no real DB needed
def fake_db():
    yield {"fake": True}

# In test
app.dependency_overrides[get_db] = fake_db
```

---

## 9. Pytest

```python
from fastapi.testclient import TestClient

client = TestClient(app)

def test_home():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json() == {"message": "Hello"}

def test_create_user():
    res = client.post("/users", json={"name": "John", "email": "j@b.com", "password": "secret123"})
    assert res.status_code == 201
    assert res.json()["name"] == "John"

def test_not_found():
    res = client.get("/users/999")
    assert res.status_code == 404
```

```bash
pytest -v
```

---

## 10. Health Check

```python
@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}
```

Kubernetes, load balancers, and monitoring tools ping this endpoint.

---

## 11. Logging

```python
import logging

logger = logging.getLogger(__name__)

# Never: print(user)
# Always: logger.info("User created", extra={"user_id": user.id})

@app.post("/users")
async def create_user(user: UserCreate):
    logger.info(f"Creating user: {user.email}")
    # ...
    logger.info(f"User created: id={new_user.id}")
    return new_user
```

---

## 🧠 Interview Questions — Advanced FastAPI

| # | Question | Key Answer |
|---|---|---|
| 1 | When NOT to use async? | CPU-bound work (computation, ML, image processing) |
| 2 | Background tasks use case? | Email, notifications, log processing — non-blocking |
| 3 | `requests` vs `httpx`? | requests = sync (blocks). httpx = async-compatible |
| 4 | WebSocket vs HTTP? | HTTP = request/response. WS = persistent bidirectional |
| 5 | How to test FastAPI? | `TestClient` from `fastapi.testclient` with pytest |
| 6 | Dependency override? | Replace real deps with fakes in tests without changing code |
| 7 | Redis caching pattern? | Check cache → miss → fetch DB → save cache → return |
| 8 | Health check purpose? | K8s/load balancers ping it to check if service is alive |
| 9 | Why logging over print? | Structured, leveled, configurable, production-ready |
| 10 | Large file upload? | Read in chunks, stream to disk/cloud, never `await file.read()` |

---

## 🔗 What's Next?

→ [Phase 9: Production FastAPI](../09_Production_FastAPI/theory.md)
