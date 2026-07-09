"""Phase 8 — Advanced FastAPI: All features in one app (~140 lines)
Run: pip install fastapi uvicorn httpx python-multipart
Then: uvicorn advanced_app:app --reload
"""
import asyncio, json, time, logging
from fastapi import FastAPI, BackgroundTasks, Depends, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI(title="Advanced FastAPI")
logger = logging.getLogger(__name__)

# ── 1. Background Tasks ──
def send_email_task(to: str, subject: str):
    """Runs AFTER response is sent (non-blocking)."""
    time.sleep(1)  # simulate email sending
    logger.info(f"Email sent to {to}: {subject}")

@app.post("/notify")
async def notify(email: str, bg: BackgroundTasks):
    bg.add_task(send_email_task, email, "Welcome!")
    return {"message": "Notification queued"}  # returns immediately

# ── 2. File Upload ──
@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    # In production: save to S3/disk, validate type & size
    return {"filename": file.filename, "size": len(content), "type": file.content_type}

@app.post("/upload-multiple")
async def upload_multiple(files: list[UploadFile] = File(...)):
    return [{"name": f.filename, "size": f.size} for f in files]

# ── 3. WebSocket (echo server) ──
connected_clients: list[WebSocket] = []

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    connected_clients.append(ws)
    try:
        while True:
            data = await ws.receive_text()
            # Broadcast to all connected clients
            for client in connected_clients:
                await client.send_text(f"Broadcast: {data}")
    except WebSocketDisconnect:
        connected_clients.remove(ws)

# ── 4. External API Calls (httpx) ──
import httpx

@app.get("/github/{username}")
async def github_user(username: str):
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"https://api.github.com/users/{username}")
        if resp.status_code != 200:
            raise HTTPException(404, f"GitHub user '{username}' not found")
        data = resp.json()
        return {"login": data["login"], "name": data.get("name"), "repos": data["public_repos"]}

# ── 5. Redis Cache Simulation ──
_cache: dict[str, str] = {}  # In production: use redis.asyncio

async def cache_get(key: str) -> str | None:
    await asyncio.sleep(0.001); return _cache.get(key)

async def cache_set(key: str, value: str, ttl: int = 300):
    await asyncio.sleep(0.001); _cache[key] = value

fake_db = {1: {"id": 1, "name": "Alice"}, 2: {"id": 2, "name": "Bob"}}

@app.get("/cached-users/{user_id}")
async def get_cached_user(user_id: int):
    # Check cache first
    cached = await cache_get(f"user:{user_id}")
    if cached:
        return {"source": "cache", "user": json.loads(cached)}
    # Cache miss → "database"
    user = fake_db.get(user_id)
    if not user: raise HTTPException(404, "Not found")
    await cache_set(f"user:{user_id}", json.dumps(user))
    return {"source": "db", "user": user}

# ── 6. Dependency Override (for testing) ──
class DBService:
    def get_items(self): return [{"id": 1, "name": "Real Item"}]

def get_db_service(): return DBService()

@app.get("/items")
def list_items(svc: DBService = Depends(get_db_service)):
    return svc.get_items()

# ── 7. Health Check ──
@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": time.time()}

# ── 8. Logging (structured) ──
@app.get("/logged/{item_id}")
async def logged_endpoint(item_id: int):
    logger.info(f"Fetching item {item_id}")  # Never use print() in production
    return {"id": item_id}

# ── 9. Tests (run with: pytest advanced_app.py -v) ──
def test_health():
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

def test_notify():
    client = TestClient(app)
    res = client.post("/notify?email=test@example.com")
    assert res.status_code == 200

def test_cached_user():
    client = TestClient(app)
    res = client.get("/cached-users/1")
    assert res.status_code == 200
    assert res.json()["user"]["name"] == "Alice"

def test_not_found():
    client = TestClient(app)
    assert client.get("/cached-users/999").status_code == 404

def test_dependency_override():
    """Replace real DB with fake for testing."""
    class FakeDB:
        def get_items(self): return [{"id": 99, "name": "Fake"}]
    app.dependency_overrides[get_db_service] = lambda: FakeDB()
    client = TestClient(app)
    res = client.get("/items")
    assert res.json()[0]["name"] == "Fake"
    app.dependency_overrides.clear()  # cleanup

if __name__ == "__main__":
    print("Run tests: pytest advanced_app.py -v")
    print("Run server: uvicorn advanced_app:app --reload")
