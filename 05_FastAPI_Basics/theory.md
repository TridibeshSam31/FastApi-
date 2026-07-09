# 📘 Phase 5 — FastAPI Basics (Deep Dive)

> **Duration:** Day 5–7  
> **Goal:** Master FastAPI routing, request handling, validation, middleware, CORS, and dependency injection  
> **Why it matters:** This is the core framework — everything else builds on top of this

---

## 1. What is FastAPI?

FastAPI is a modern Python web framework built on:
- **Starlette** — ASGI framework (handles HTTP, WebSockets, middleware)
- **Pydantic** — Data validation (handles request/response)
- **Uvicorn** — ASGI server (runs the app)

```
Client → Uvicorn (ASGI server) → Starlette (routing) → FastAPI (your code) → Pydantic (validation)
```

### Hello World

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hello, World!"}
```

```bash
uvicorn app:app --reload
```

Auto-generated docs at:
- `http://localhost:8000/docs` — Swagger UI
- `http://localhost:8000/redoc` — ReDoc

---

## 2. Routing

### HTTP Methods

```python
@app.get("/users")          # Read
@app.post("/users")         # Create
@app.put("/users/{id}")     # Full update
@app.patch("/users/{id}")   # Partial update
@app.delete("/users/{id}")  # Delete
```

### APIRouter — Modular Routes

```python
from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/")
def get_users():
    return []

@router.get("/{user_id}")
def get_user(user_id: int):
    return {"id": user_id}

# main.py
app.include_router(router)
```

> 🎯 **This is like `express.Router()` in Node.js**

---

## 3. Path Parameters

```python
@app.get("/users/{user_id}")
def get_user(user_id: int):    # Auto-validated as int
    return {"id": user_id}

# /users/abc → 422 Validation Error (not int)
# /users/42  → {"id": 42}
```

### Enum Path Params

```python
from enum import Enum

class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"

@app.get("/roles/{role}")
def get_role(role: Role):
    return {"role": role.value}
```

---

## 4. Query Parameters

```python
@app.get("/users")
def get_users(
    skip: int = 0,              # Optional with default
    limit: int = 10,
    search: str | None = None   # Optional, nullable
):
    return {"skip": skip, "limit": limit, "search": search}

# GET /users?skip=20&limit=5&search=john
```

### Query Validation

```python
from fastapi import Query

@app.get("/items")
def get_items(
    q: str = Query(min_length=3, max_length=50),
    page: int = Query(ge=1, default=1)
):
    return {"q": q, "page": page}
```

---

## 5. Request Body (Pydantic)

```python
from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    name: str = Field(min_length=2)
    email: str
    password: str = Field(min_length=8)

@app.post("/users", status_code=201)
def create_user(user: UserCreate):
    return {"id": 1, **user.model_dump(exclude={"password"})}
```

> FastAPI automatically validates the request body against the Pydantic model and returns 422 on failure.

---

## 6. Response Model

```python
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    # No password field — never exposed!

@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate):
    return {"id": 1, **user.model_dump()}
    # Password is auto-filtered by response_model
```

---

## 7. Status Codes

```python
from fastapi import status

@app.post("/users", status_code=status.HTTP_201_CREATED)
def create(): return {}

@app.delete("/users/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(id: int): return None
```

| Code | Meaning | When |
|---|---|---|
| 200 | OK | GET success |
| 201 | Created | POST success |
| 204 | No Content | DELETE success |
| 400 | Bad Request | Client error |
| 401 | Unauthorized | Not logged in |
| 403 | Forbidden | Logged in but not allowed |
| 404 | Not Found | Resource doesn't exist |
| 422 | Unprocessable | Validation error |
| 500 | Server Error | Bug in your code |

---

## 8. HTTPException

```python
from fastapi import HTTPException

@app.get("/users/{user_id}")
def get_user(user_id: int):
    user = db.get(user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"User {user_id} not found"
        )
    return user
```

---

## 9. Dependency Injection

FastAPI's **killer feature**. Replaces middleware for most use cases.

```python
from fastapi import Depends

# Simple dependency
def get_db():
    db = SessionLocal()
    try:
        yield db        # Provide to route
    finally:
        db.close()      # Cleanup after response

@app.get("/users")
def get_users(db = Depends(get_db)):
    return db.query(User).all()
```

### Chained Dependencies

```python
def get_current_user(token: str = Depends(oauth2_scheme)):
    user = verify_token(token)
    return user

def admin_only(user = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Forbidden")
    return user

@app.delete("/users/{id}")
def delete_user(id: int, admin = Depends(admin_only)):
    return {"deleted": id}
```

### Class-based Dependencies

```python
class Pagination:
    def __init__(self, skip: int = 0, limit: int = 10):
        self.skip = skip
        self.limit = limit

@app.get("/items")
def get_items(pagination: Pagination = Depends()):
    return {"skip": pagination.skip, "limit": pagination.limit}
```

> 🎯 **Interview Q:** What is Dependency Injection in FastAPI?  
> **A:** DI allows you to declare what a route needs (DB session, current user, pagination). FastAPI resolves dependencies automatically, runs them before the route, and handles cleanup.

---

## 10. Middleware

```python
from fastapi.middleware.cors import CORSMiddleware
import time

# Custom middleware
@app.middleware("http")
async def timing_middleware(request, call_next):
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(time.time() - start)
    return response
```

---

## 11. CORS

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

> Without CORS, your React/Next.js frontend can't call your API.

---

## 12. Form Data & Headers

```python
from fastapi import Header, Form

@app.post("/login")
def login(
    username: str = Form(),
    password: str = Form()
):
    return {"username": username}

@app.get("/items")
def items(user_agent: str = Header()):
    return {"user_agent": user_agent}
```

---

## 13. Multiple Response Types

```python
from fastapi.responses import JSONResponse, RedirectResponse, HTMLResponse

@app.get("/redirect")
def redirect():
    return RedirectResponse(url="/docs")

@app.get("/html", response_class=HTMLResponse)
def html():
    return "<h1>Hello HTML</h1>"

@app.get("/custom")
def custom():
    return JSONResponse(
        content={"msg": "custom"},
        status_code=200,
        headers={"X-Custom": "value"}
    )
```

---

## 14. Lifespan Events (Startup/Shutdown)

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting up...")
    yield
    # Shutdown
    print("Shutting down...")

app = FastAPI(lifespan=lifespan)
```

---

## 🧠 Interview Questions — FastAPI Basics

| # | Question | Key Answer |
|---|---|---|
| 1 | What is FastAPI built on? | Starlette (ASGI) + Pydantic (validation) |
| 2 | How does request validation work? | Pydantic models auto-validate, return 422 on failure |
| 3 | `Depends()` purpose? | Dependency injection — DB sessions, auth, pagination |
| 4 | `response_model` purpose? | Filters response fields (e.g., hides password) |
| 5 | 401 vs 403? | 401 = not authenticated, 403 = authenticated but not authorized |
| 6 | Path vs Query params? | Path = `/users/{id}`, Query = `/users?page=1` |
| 7 | How does CORS work? | Middleware that adds headers allowing cross-origin requests |
| 8 | `yield` in Depends? | Setup → yield resource → cleanup (like context manager) |
| 9 | APIRouter purpose? | Modular routing (like express.Router) |
| 10 | Auto-generated docs? | `/docs` (Swagger) and `/redoc` — from Pydantic schemas |

---

## 🔗 What's Next?

→ [Phase 6: SQLAlchemy & Database](../06_SQLAlchemy_Database/theory.md)
