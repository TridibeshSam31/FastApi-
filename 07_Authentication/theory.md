# 📘 Phase 7 — Authentication (Deep Dive)

> **Duration:** Day 9–10  
> **Goal:** Master JWT auth, password hashing, protected routes, role-based access  
> **Why it matters:** 90% of internship assignments require authentication

---

## 1. Authentication vs Authorization

| | Authentication | Authorization |
|---|---|---|
| Question | "Who are you?" | "What can you do?" |
| Examples | Login, Signup, JWT verify | Admin dashboard, Delete user |
| HTTP Code | 401 Unauthorized | 403 Forbidden |

> 🎯 **Interview Favorite:** "Difference between 401 and 403?"  
> - **401** = Not authenticated (missing/invalid token)  
> - **403** = Authenticated but not authorized (user can't access admin)

---

## 2. JWT Flow (Draw This in Interviews)

```
Client → POST /login (email + password)
    ↓
FastAPI → Check email → Check password hash
    ↓
Create JWT (payload: {sub: user_id, exp: timestamp})
    ↓
Return {access_token: "eyJ...", token_type: "bearer"}
    ↓
Client stores JWT (localStorage/cookie)
    ↓
Client → GET /profile (Header: Authorization: Bearer eyJ...)
    ↓
FastAPI → Verify JWT → Extract user_id → Return user data
```

---

## 3. Password Hashing

**NEVER store plain passwords in the database.**

```
password → hash → database
login    → hash(input) → compare with stored hash
```

```python
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

# Hash
hashed = password_hash.hash("secret123")
# $argon2id$v=19$...  (different every time due to salt)

# Verify
password_hash.verify("secret123", hashed)   # True
password_hash.verify("wrong", hashed)        # False
```

### Why Hash Changes Every Time?

Each hash includes a random **salt**. Same password → different hash for different users. If database leaks, attacker can't match identical passwords.

> 🎯 **Interview Q:** Hashing vs Encryption?  
> - **Hashing** = One-way (can't reverse). Used for passwords.  
> - **Encryption** = Two-way (can decrypt with key). Used for data in transit.

---

## 4. JWT (JSON Web Token)

### Structure

```
xxxxx.yyyyy.zzzzz
Header.Payload.Signature
```

### Payload (Claims)

```json
{
    "sub": "user_id_1",
    "role": "admin",
    "exp": 1234567890
}
```

**Never put password in JWT. JWT is signed, NOT encrypted. Anyone can read the payload.**

### Create & Decode

```python
from jose import jwt
from datetime import datetime, timedelta

SECRET = "super-secret-key"
ALGORITHM = "HS256"

# Create
payload = {
    "sub": "1",
    "exp": datetime.utcnow() + timedelta(hours=1)
}
token = jwt.encode(payload, SECRET, algorithm=ALGORITHM)

# Decode
data = jwt.decode(token, SECRET, algorithms=[ALGORITHM])
# {"sub": "1"}
```

---

## 5. OAuth2PasswordBearer

FastAPI's built-in token extraction:

```python
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Automatically extracts token from:
# Authorization: Bearer eyJ...
# Returns just "eyJ..." as a string
```

---

## 6. Current User Dependency (Company-Level Pattern)

```python
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(401, "Invalid token")
    except JWTError:
        raise HTTPException(401, "Invalid token")
    
    user = db.get(user_id)
    if not user:
        raise HTTPException(401, "User not found")
    return user

@app.get("/me")
def me(current_user = Depends(get_current_user)):
    return current_user
```

**Every company uses this pattern. Master it.**

---

## 7. Role-Based Authorization

```python
def admin_only(current_user = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(403, "Admin access required")
    return current_user

@app.delete("/users/{id}")
def delete_user(id: int, admin = Depends(admin_only)):
    return {"deleted": id}
```

---

## 8. Signup Flow

```
POST /signup
    ↓
Receive email + password
    ↓
Check if user exists → 409 Conflict
    ↓
Hash password
    ↓
Save to database
    ↓
Return user (without password)
```

---

## 9. Login Flow

```
POST /login
    ↓
Find user by email → 401 if not found
    ↓
Verify password hash → 401 if wrong
    ↓
Generate JWT
    ↓
Return {access_token, token_type: "bearer"}
```

---

## 10. Refresh Tokens

| | Access Token | Refresh Token |
|---|---|---|
| Lifetime | 15 minutes | 7 days |
| Purpose | API access | Get new access token |
| Storage | Memory / Cookie | HttpOnly cookie |

```
Access token expired
    ↓
POST /refresh (with refresh token)
    ↓
Verify refresh token
    ↓
Generate new access token
    ↓
Return new access token
```

---

## 11. Security File Structure

```
app/
├── core/
│   └── security.py      ← hash, verify, create_jwt, decode_jwt
├── routers/
│   └── auth.py           ← /signup, /login, /refresh
├── schemas/
│   └── auth.py           ← LoginRequest, TokenResponse
├── services/
│   └── auth_service.py   ← signup logic, login logic
└── dependencies.py       ← get_current_user, admin_only
```

**Never put JWT logic in the router. Keep it in `security.py`.**

---

## 🧠 Interview Questions — Authentication

| # | Question | Key Answer |
|---|---|---|
| 1 | Authentication vs Authorization? | Auth = who you are. Authz = what you can do |
| 2 | 401 vs 403? | 401 = not logged in. 403 = logged in but forbidden |
| 3 | Why hash passwords? | One-way, can't reverse. Protects against DB leaks |
| 4 | Hashing vs Encryption? | Hashing = one-way. Encryption = two-way with key |
| 5 | JWT structure? | Header.Payload.Signature (Base64 encoded) |
| 6 | Why not put password in JWT? | JWT is signed, not encrypted. Anyone can read payload |
| 7 | Why does hash change each time? | Salt — random value mixed in. Prevents rainbow table attacks |
| 8 | Access vs Refresh token? | Access = short-lived (15min). Refresh = long-lived (7days) |
| 9 | Where to store JWT? | HttpOnly cookie (safest) or localStorage (common in SPAs) |
| 10 | What is Bearer token? | Token type in Authorization header: `Bearer <token>` |

---

## 🔗 What's Next?

→ [Phase 8: Advanced FastAPI](../08_Advanced_FastAPI/theory.md)
