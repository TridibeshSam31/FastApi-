# ⚡ FastAPI Cheatsheet — Quick Reference

## Python One-Liners
```python
evens = [x for x in range(100) if x%2==0]           # List comprehension
squared = {x: x**2 for x in range(10)}               # Dict comprehension
first, *rest = [1,2,3,4,5]                            # Star unpack
config = {**defaults, "debug": True}                  # Dict merge
sorted(users, key=lambda u: u["age"])                 # Sort by key
```

## FastAPI Essentials
```python
from fastapi import FastAPI, Depends, HTTPException, Query, Path, Header, status
from fastapi import APIRouter, BackgroundTasks, UploadFile, File, WebSocket
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict
```

## Route Patterns
```python
@app.get("/users")                                    # List
@app.get("/users/{id}")                               # Get one
@app.post("/users", status_code=201)                  # Create
@app.patch("/users/{id}")                             # Partial update
@app.delete("/users/{id}", status_code=204)           # Delete
```

## Pydantic Schemas
```python
class UserCreate(BaseModel):                          # Request
    name: str = Field(min_length=2)
    email: str
    password: str = Field(min_length=8)

class UserResponse(BaseModel):                        # Response (no password!)
    model_config = ConfigDict(from_attributes=True)
    id: int; name: str; email: str

class UserUpdate(BaseModel):                          # Partial update
    name: str | None = None
    email: str | None = None
```

## Dependency Injection
```python
def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def get_current_user(token = Depends(oauth2_scheme), db = Depends(get_db)):
    payload = jwt.decode(token, SECRET, algorithms=["HS256"])
    return db.get(User, int(payload["sub"]))

@app.get("/me")
def me(user = Depends(get_current_user)): return user
```

## SQLAlchemy 2.0
```python
# Model
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")

# CRUD
db.add(user); db.commit(); db.refresh(user)           # Create
db.execute(select(User)).scalars().all()               # Read all
db.execute(select(User).where(User.id==1)).scalar_one_or_none()  # Read one
user.name = "New"; db.commit()                         # Update
db.delete(user); db.commit()                           # Delete

# Pagination
select(User).offset(20).limit(10)

# Eager load (fix N+1)
select(User).options(joinedload(User.posts))
```

## JWT Auth
```python
# Hash: pwd_hash.hash("password")
# Verify: pwd_hash.verify("password", hashed)
# Create: jwt.encode({"sub": "1", "exp": ...}, SECRET, algorithm="HS256")
# Decode: jwt.decode(token, SECRET, algorithms=["HS256"])
```

## HTTP Status Codes
```
200 OK          201 Created       204 No Content
400 Bad Request 401 Unauthorized  403 Forbidden
404 Not Found   409 Conflict      422 Validation Error
500 Server Error
```

## Docker
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Commands
```bash
uvicorn app.main:app --reload                          # Dev server
pytest -v                                              # Run tests
alembic revision --autogenerate -m "msg"               # Create migration
alembic upgrade head                                   # Apply migrations
pip freeze > requirements.txt                          # Save deps
docker compose up -d                                   # Start containers
```
