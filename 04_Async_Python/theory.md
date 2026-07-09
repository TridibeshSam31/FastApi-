# 📘 Phase 4 — Async Python (Deep Dive)

> **Duration:** Day 4–5  
> **Goal:** Master async/await — the engine that makes FastAPI fast  
> **Why it matters:** FastAPI is an ASGI framework. Without understanding async, you'll write slow, blocking code

---

## 1. ASGI vs WSGI — Interview Must-Know

### WSGI (Old Python — Flask, Django)

```
Request A → Worker 1 → Database (200ms wait) → Response A
Request B → Worker 2 → Database (200ms wait) → Response B
Request C → ❌ No free worker → Queued
```

Each worker handles **one request at a time**. If the database takes 200ms, the worker is **blocked** doing nothing.

### ASGI (Modern — FastAPI)

```
Request A → Worker → Database (start) → 🔄 Worker FREE
Request B → Worker → API call (start) → 🔄 Worker FREE
Request C → Worker → Redis (start) → 🔄 Worker FREE
Database done → Response A
API done → Response B
Redis done → Response C
```

One worker handles **multiple requests concurrently**. During I/O waits, the worker picks up new requests.

> 🎯 **Interview Q:** Why is FastAPI faster than Flask?  
> **A:** FastAPI uses ASGI (async). During I/O waits (DB, API calls), the event loop handles other requests. Flask uses WSGI — each worker blocks on one request at a time.

---

## 2. Sync vs Async

### Synchronous (Blocking)

```python
import time

def task_a():
    print("Task A: starting")
    time.sleep(2)               # ❌ Blocks the entire thread
    print("Task A: done")

def task_b():
    print("Task B: starting")
    time.sleep(2)               # ❌ Blocks again
    print("Task B: done")

task_a()
task_b()
# Total: ~4 seconds (sequential)
```

### Asynchronous (Non-blocking)

```python
import asyncio

async def task_a():
    print("Task A: starting")
    await asyncio.sleep(2)      # ✅ Non-blocking — yields control
    print("Task A: done")

async def task_b():
    print("Task B: starting")
    await asyncio.sleep(2)      # ✅ Non-blocking
    print("Task B: done")

async def main():
    await asyncio.gather(task_a(), task_b())

asyncio.run(main())
# Total: ~2 seconds (concurrent!)
```

---

## 3. The Event Loop

```
Event Loop
    │
    ├── Task A (waiting for DB)     → Suspended
    ├── Task B (waiting for API)    → Suspended
    ├── Task C (ready to run)       → Running ←
    │
    └── When Task A's DB responds → Resume Task A
```

The event loop is a single-threaded scheduler that:
1. Runs coroutines until they `await` something
2. Suspends the coroutine
3. Runs another ready coroutine
4. Resumes when the awaited result is ready

> 🎯 **Interview Q:** What is the event loop?  
> **A:** A single-threaded scheduler that manages concurrent I/O operations. It runs coroutines cooperatively — when one awaits, another runs. Exactly like Node.js's event loop.

---

## 4. Coroutines

A coroutine is a function defined with `async def`. It can be paused and resumed.

```python
# Regular function — runs to completion
def sync_func():
    return "Hello"

# Coroutine — can be paused with await
async def async_func():
    return "Hello"

# Calling a coroutine returns a coroutine object, NOT the result
result = async_func()        # <coroutine object>
result = await async_func()  # "Hello" (inside async context)
```

### Rules

```python
# ✅ await inside async def
async def good():
    await asyncio.sleep(1)

# ❌ await inside regular def
def bad():
    await asyncio.sleep(1)    # SyntaxError!

# ✅ Call sync from async
async def mixed():
    result = regular_function()      # OK
    result = await async_function()  # OK

# ❌ await from sync
def sync():
    await async_function()    # SyntaxError!
```

---

## 5. asyncio.gather() — Run Tasks Concurrently

```python
import asyncio
import time

async def fetch_user():
    await asyncio.sleep(1)    # Simulate DB call
    return {"id": 1, "name": "John"}

async def fetch_posts():
    await asyncio.sleep(1.5)  # Simulate DB call
    return [{"id": 1, "title": "Hello"}]

async def fetch_comments():
    await asyncio.sleep(0.5)  # Simulate DB call
    return [{"id": 1, "text": "Nice!"}]

async def main():
    start = time.time()
    
    # Sequential — BAD (3 seconds)
    # user = await fetch_user()
    # posts = await fetch_posts()
    # comments = await fetch_comments()
    
    # Concurrent — GOOD (1.5 seconds)
    user, posts, comments = await asyncio.gather(
        fetch_user(),
        fetch_posts(),
        fetch_comments()
    )
    
    elapsed = time.time() - start
    print(f"Results fetched in {elapsed:.2f}s")
    print(f"User: {user}")
    print(f"Posts: {posts}")
    print(f"Comments: {comments}")

asyncio.run(main())
```

---

## 6. When to Use Async vs Sync

### ✅ Use Async For (I/O Bound)

```python
# Database queries
result = await db.execute(select(User))

# HTTP requests
response = await httpx_client.get("https://api.example.com")

# Redis cache
value = await redis.get("key")

# File I/O (using aiofiles)
async with aiofiles.open("file.txt") as f:
    data = await f.read()

# WebSocket communication
data = await websocket.receive_text()
```

### ❌ Don't Use Async For (CPU Bound)

```python
# Heavy computation — use regular def or ProcessPoolExecutor
def compute_heavy():
    return sum(i**2 for i in range(10_000_000))

# Image processing
def resize_image(image):
    return process(image)

# ML inference
def predict(model, data):
    return model.predict(data)
```

> 🎯 **Interview Q:** When should you NOT use async?  
> **A:** For CPU-bound work (computation, image processing, ML). Async is for I/O-bound work where you're waiting for external resources. CPU work in async blocks the event loop.

---

## 7. FastAPI: async def vs def

```python
from fastapi import FastAPI

app = FastAPI()

# Async route — runs directly on the event loop
@app.get("/async")
async def async_route():
    result = await some_async_db_call()
    return result

# Sync route — FastAPI runs it in a thread pool automatically
@app.get("/sync")
def sync_route():
    result = some_sync_db_call()
    return result
```

### Decision Matrix

| Route Type | I/O Library | Use |
|---|---|---|
| Async DB (asyncpg) | `async def` + `await` | ✅ Best performance |
| Sync DB (psycopg2) | `def` (no async) | ✅ FastAPI handles threading |
| CPU-heavy work | `def` (no async) | ✅ Runs in thread pool |
| Mixed | Depends on bottleneck | Analyze case by case |

> ⚠️ **Critical Rule:** Never use `time.sleep()` in `async def`. Use `await asyncio.sleep()`. Never use synchronous `requests` library in `async def`. Use `httpx` instead.

---

## 8. Async Context Managers

```python
# Sync context manager
with open("file.txt") as f:
    data = f.read()

# Async context manager
async with aiohttp.ClientSession() as session:
    async with session.get("https://api.example.com") as response:
        data = await response.json()

# Database session (FastAPI pattern)
async def get_db():
    async with SessionLocal() as session:
        yield session
```

---

## 9. Async Generators (FastAPI Dependencies)

```python
# This is exactly how FastAPI database dependencies work
async def get_db():
    db = AsyncSession()
    try:
        yield db          # Dependency gets the session
    finally:
        await db.close()  # Cleanup after request

# FastAPI uses it like:
@app.get("/users")
async def get_users(db = Depends(get_db)):
    # db is the yielded session
    users = await db.execute(select(User))
    return users.scalars().all()
    # After response, finally block runs → db.close()
```

---

## 10. Error Handling in Async

```python
async def risky_operation():
    try:
        result = await external_api_call()
        return result
    except asyncio.TimeoutError:
        print("Request timed out!")
        return None
    except Exception as e:
        print(f"Error: {e}")
        raise

# Timeout wrapper
async def with_timeout():
    try:
        result = await asyncio.wait_for(
            slow_operation(),
            timeout=5.0         # 5 second timeout
        )
    except asyncio.TimeoutError:
        print("Operation timed out!")
```

---

## 11. Uvicorn — The ASGI Server

```bash
# Development
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# With Gunicorn (production)
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### How Uvicorn Works

```
Uvicorn (ASGI Server)
    │
    ├── Event Loop
    │   ├── Handle Request A
    │   ├── Handle Request B (concurrent)
    │   └── Handle Request C (concurrent)
    │
    └── Worker Process (optional multiple)
```

> 🎯 **Interview Q:** What is Uvicorn?  
> **A:** Uvicorn is an ASGI server implementation. It receives HTTP requests and passes them to your FastAPI app. It uses `uvloop` (a fast event loop) for high performance. In production, pair it with Gunicorn for multi-process scaling.

---

## 12. httpx — Async HTTP Client

```python
import httpx

# Async usage (inside async def)
async def fetch_github_user(username: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.github.com/users/{username}"
        )
        response.raise_for_status()
        return response.json()

# With timeout
async with httpx.AsyncClient(timeout=10.0) as client:
    response = await client.get("https://api.example.com")
```

> **Why not `requests`?** The `requests` library is synchronous. Using it inside `async def` blocks the event loop. Use `httpx` for async HTTP calls.

---

## 🧠 Interview Questions — Async Python

| # | Question | Key Answer |
|---|---|---|
| 1 | ASGI vs WSGI? | ASGI supports async I/O, WSGI is synchronous per-request |
| 2 | What is a coroutine? | An async function that can be paused/resumed with await |
| 3 | What does `await` do? | Suspends the coroutine, yields control to the event loop |
| 4 | `asyncio.gather()` vs sequential? | gather runs tasks concurrently, sequential runs one after another |
| 5 | When NOT to use async? | CPU-bound work (computation, ML, image processing) |
| 6 | `time.sleep()` vs `asyncio.sleep()`? | time.sleep blocks everything, asyncio.sleep yields control |
| 7 | `requests` vs `httpx`? | requests is sync (blocks), httpx supports async |
| 8 | What is the event loop? | Single-threaded scheduler managing concurrent I/O operations |
| 9 | `async def` vs `def` in FastAPI? | async def runs on event loop, def runs in thread pool |
| 10 | What is Uvicorn? | ASGI server that runs FastAPI apps, uses uvloop |

---

## 🔗 What's Next?

→ [Phase 5: FastAPI Basics](../05_FastAPI_Basics/theory.md)
