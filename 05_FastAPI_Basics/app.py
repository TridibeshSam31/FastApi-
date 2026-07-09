"""Phase 5 — FastAPI Basics: All concepts in ~140 lines
Run: pip install fastapi uvicorn python-multipart
Then: uvicorn app:app --reload
"""
from contextlib import asynccontextmanager
from enum import Enum
import time
from fastapi import FastAPI, APIRouter, Depends, HTTPException, Query, Header, Form, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from pydantic import BaseModel, Field

# Lifespan (startup/shutdown)
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Starting up..."); yield; print("👋 Shutting down...")

app = FastAPI(title="FastAPI Basics", version="1.0.0", lifespan=lifespan)

# CORS
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# Timing Middleware
@app.middleware("http")
async def timing(request, call_next):
    start = time.time(); response = await call_next(request)
    response.headers["X-Process-Time"] = f"{time.time()-start:.4f}s"; return response

# ── Pydantic Schemas ──
class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: str
    password: str = Field(min_length=8)

class UserResponse(BaseModel):
    id: int; name: str; email: str; is_active: bool = True

class UserUpdate(BaseModel):
    name: str | None = None; email: str | None = None

# ── Fake DB ──
fake_db: dict[int, dict] = {
    1: {"id": 1, "name": "Alice", "email": "alice@example.com", "is_active": True},
    2: {"id": 2, "name": "Bob", "email": "bob@example.com", "is_active": True},
}

# ── Dependencies ──
class Pagination:
    def __init__(self, skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
        self.skip, self.limit = skip, limit

def get_db():
    db = fake_db  # In real app: yield session, then close
    try: yield db
    finally: pass  # db.close() in production

# ── Enum Path Param ──
class Role(str, Enum):
    ADMIN = "admin"; USER = "user"

# ── Routes ──
@app.get("/")
def home():
    return {"message": "Hello, FastAPI!"}

@app.get("/health")
def health():
    return {"status": "ok"}

# Path parameters (auto-validated as int)
@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db=Depends(get_db)):
    if user_id not in db:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    return db[user_id]

# Query parameters + pagination dependency
@app.get("/users", response_model=list[UserResponse])
def get_users(search: str | None = None, page: Pagination = Depends(), db=Depends(get_db)):
    users = list(db.values())
    if search:
        users = [u for u in users if search.lower() in u["name"].lower()]
    return users[page.skip : page.skip + page.limit]

# POST with status code + response_model (password auto-filtered)
@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db=Depends(get_db)):
    new_id = max(db.keys()) + 1 if db else 1
    db[new_id] = {"id": new_id, "name": user.name, "email": user.email, "is_active": True}
    return db[new_id]

# PATCH — partial update
@app.patch("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, updates: UserUpdate, db=Depends(get_db)):
    if user_id not in db: raise HTTPException(404, "Not found")
    for k, v in updates.model_dump(exclude_none=True).items():
        db[user_id][k] = v
    return db[user_id]

# DELETE
@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db=Depends(get_db)):
    if user_id not in db: raise HTTPException(404, "Not found")
    del db[user_id]

# Enum path param
@app.get("/roles/{role}")
def get_role(role: Role):
    return {"role": role.value, "permissions": ["read"] if role == Role.USER else ["read","write","delete"]}

# Query validation
@app.get("/search")
def search(q: str = Query(min_length=3, max_length=50), page: int = Query(ge=1, default=1)):
    return {"query": q, "page": page}

# Form data
@app.post("/login-form")
def login_form(username: str = Form(), password: str = Form()):
    return {"username": username}

# Headers
@app.get("/headers")
def read_headers(user_agent: str = Header(default=None)):
    return {"user_agent": user_agent}

# Custom responses
@app.get("/html", response_class=HTMLResponse)
def html_page():
    return "<h1>Hello HTML</h1><p>This is an HTML response</p>"

@app.get("/custom-json")
def custom_json():
    return JSONResponse(content={"msg": "custom"}, headers={"X-Custom": "value"})

# ── APIRouter (modular) ──
items_router = APIRouter(prefix="/items", tags=["Items"])

@items_router.get("/")
def list_items():
    return [{"id": 1, "name": "Widget"}, {"id": 2, "name": "Gadget"}]

@items_router.get("/{item_id}")
def get_item(item_id: int):
    return {"id": item_id, "name": f"Item {item_id}"}

app.include_router(items_router)
