"""Phase 7 — Authentication: Complete JWT auth flow in ~130 lines
Run: pip install fastapi uvicorn python-jose[cryptography] pwdlib
Then: uvicorn auth_app:app --reload
"""
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from pydantic import BaseModel, Field
from pwdlib import PasswordHash

# ── Config ──
SECRET_KEY = "your-super-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE = 30  # minutes

app = FastAPI(title="Auth Demo")
pwd_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# ── Schemas ──
class UserCreate(BaseModel):
    name: str = Field(min_length=2)
    email: str
    password: str = Field(min_length=8)

class UserResponse(BaseModel):
    id: int; name: str; email: str; role: str

class TokenResponse(BaseModel):
    access_token: str; token_type: str = "bearer"

# ── Fake DB ──
fake_users_db: dict[int, dict] = {}
next_id = 1

# ── Security Utils (normally in core/security.py) ──
def hash_password(password: str) -> str:
    return pwd_hash.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_hash.verify(plain, hashed)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE))
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# ── Dependencies (normally in dependencies.py) ──
def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """Extract and validate JWT → return current user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id: raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = fake_users_db.get(int(user_id))
    if not user: raise credentials_exception
    return user

def admin_only(current_user: dict = Depends(get_current_user)) -> dict:
    """Authorization: must be admin role."""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return current_user

# ── Routes ──
@app.post("/signup", response_model=UserResponse, status_code=201)
def signup(user: UserCreate):
    global next_id
    # Check if email exists
    for u in fake_users_db.values():
        if u["email"] == user.email:
            raise HTTPException(409, "Email already registered")
    # Hash password & save
    db_user = {
        "id": next_id, "name": user.name, "email": user.email,
        "password": hash_password(user.password),
        "role": "admin" if next_id == 1 else "user",  # first user = admin
    }
    fake_users_db[next_id] = db_user; next_id += 1
    return db_user

@app.post("/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends()):
    # Find user by email (form.username = email in OAuth2 spec)
    user = next((u for u in fake_users_db.values() if u["email"] == form.username), None)
    if not user or not verify_password(form.password, user["password"]):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    # Generate JWT
    token = create_access_token({"sub": str(user["id"]), "role": user["role"]})
    return {"access_token": token}

@app.get("/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_user)):
    """Protected route — requires valid JWT."""
    return current_user

@app.get("/admin/users", response_model=list[UserResponse])
def admin_get_users(admin: dict = Depends(admin_only)):
    """Admin-only route — requires admin role."""
    return list(fake_users_db.values())

@app.delete("/admin/users/{user_id}", status_code=204)
def admin_delete_user(user_id: int, admin: dict = Depends(admin_only)):
    if user_id not in fake_users_db: raise HTTPException(404, "User not found")
    if user_id == admin["id"]: raise HTTPException(400, "Cannot delete yourself")
    del fake_users_db[user_id]

# ── Demo: Password Hashing (run directly) ──
if __name__ == "__main__":
    print("=== Password Hashing Demo ===")
    h1 = hash_password("secret123"); h2 = hash_password("secret123")
    print(f"Hash 1: {h1[:40]}...")
    print(f"Hash 2: {h2[:40]}... (different due to salt!)")
    print(f"Verify correct: {verify_password('secret123', h1)}")
    print(f"Verify wrong:   {verify_password('wrong', h1)}")
    print("\n=== JWT Demo ===")
    token = create_access_token({"sub": "1", "role": "admin"})
    print(f"Token: {token[:50]}...")
    decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    print(f"Decoded: {decoded}")
