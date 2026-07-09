# 📘 Phase 3 — Type Hints & Pydantic (Deep Dive)

> **Duration:** Day 3–4  
> **Goal:** Master Python's type system and Pydantic v2 — the backbone of FastAPI  
> **Why it matters:** FastAPI is built on top of Pydantic. Without Pydantic mastery, you can't build production FastAPI

---

## 1. Type Hints — The Foundation

Python is dynamically typed, but **type hints** add static type information. They don't enforce types at runtime — but tools like `mypy`, IDE autocomplete, and **FastAPI** use them heavily.

### Basic Type Hints

```python
# Variables
name: str = "Tridibesh"
age: int = 20
height: float = 5.9
is_active: bool = True

# Functions
def add(a: int, b: int) -> int:
    return a + b

def greet(name: str) -> None:
    print(f"Hello, {name}")
```

### Collection Types

```python
# Python 3.9+ (use lowercase)
names: list[str] = ["Alice", "Bob"]
scores: dict[str, int] = {"Alice": 95, "Bob": 87}
coordinates: tuple[float, float] = (10.5, 20.3)
unique_ids: set[int] = {1, 2, 3}

# Nested collections
users: list[dict[str, str]] = [
    {"name": "Alice", "email": "alice@example.com"}
]

# Python 3.8 and earlier (need imports)
from typing import List, Dict, Tuple, Set
names: List[str] = ["Alice"]
```

### Optional & Union

```python
# Optional — value can be None
name: str | None = None        # Python 3.10+

# Union — multiple possible types
value: int | str = 42           # Python 3.10+

# Pre-3.10 syntax
from typing import Optional, Union
name: Optional[str] = None              # Same as str | None
value: Union[int, str] = 42             # Same as int | str
```

### Advanced Types

```python
from typing import Any, Literal, TypeAlias

# Any — accepts anything (avoid when possible)
data: Any = "hello"

# Literal — specific values only
status: Literal["active", "inactive", "banned"] = "active"

# TypeAlias — name your complex types
UserDict: TypeAlias = dict[str, str | int]
users: list[UserDict] = [{"name": "John", "age": 25}]

# Callable — function types
from typing import Callable
handler: Callable[[int, int], int] = lambda a, b: a + b
```

> 🎯 **Interview Q:** Do type hints enforce types at runtime?  
> **A:** No! They're purely informational. Python still runs `add("a", "b")` without error from hints alone. Tools like **mypy** and **Pydantic** use them for static analysis and runtime validation respectively.

---

## 2. Pydantic v2 — Runtime Validation

Pydantic uses type hints to **validate data at runtime**. It's the `Zod` of Python.

### Comparison

| Feature | Zod (JS) | Pydantic (Python) |
|---|---|---|
| Schema definition | `z.object({...})` | `class Model(BaseModel)` |
| Validation | `.parse(data)` | `Model(**data)` |
| Error messages | `ZodError` | `ValidationError` |
| Transform | `.transform()` | `@field_validator` |
| Defaults | `.default()` | `Field(default=...)` |

### Basic Model

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    email: str
    age: int
    is_active: bool = True    # Default value

# Valid
user = User(name="John", email="john@example.com", age=25)
print(user.name)           # John
print(user.model_dump())   # {'name': 'John', 'email': '...', ...}

# Invalid — raises ValidationError
User(name="John", email="john@example.com", age="not a number")
```

### Why Pydantic Matters in FastAPI

```python
# FastAPI uses Pydantic for:
# 1. Request body validation
# 2. Response serialization
# 3. Query parameter validation
# 4. Auto-generated API docs
# 5. Settings management

@app.post("/users")
def create_user(user: User):    # ← Pydantic validates automatically
    return user
```

---

## 3. Field Validation

### Built-in Validators

```python
from pydantic import BaseModel, Field, EmailStr

class UserCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=50,
        description="User's full name"
    )
    email: EmailStr                      # pip install pydantic[email]
    age: int = Field(ge=0, le=150)       # 0 <= age <= 150
    password: str = Field(min_length=8)
    
    # Optional with default
    bio: str | None = Field(
        default=None,
        max_length=500
    )
```

### Field Constraints

| Constraint | Type | Meaning |
|---|---|---|
| `min_length` | str | Minimum string length |
| `max_length` | str | Maximum string length |
| `pattern` | str | Regex pattern match |
| `gt` | number | Greater than |
| `ge` | number | Greater than or equal |
| `lt` | number | Less than |
| `le` | number | Less than or equal |
| `multiple_of` | number | Must be multiple of |

---

## 4. Custom Validators

### Field Validator

```python
from pydantic import BaseModel, field_validator

class User(BaseModel):
    name: str
    email: str
    age: int

    @field_validator("name")
    @classmethod
    def name_must_be_capitalized(cls, v: str) -> str:
        if not v[0].isupper():
            raise ValueError("Name must start with uppercase")
        return v.strip()

    @field_validator("email")
    @classmethod
    def email_must_be_valid(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("Invalid email format")
        return v.lower()

    @field_validator("age")
    @classmethod
    def age_must_be_positive(cls, v: int) -> int:
        if v < 0 or v > 150:
            raise ValueError("Age must be between 0 and 150")
        return v
```

### Model Validator (Cross-field Validation)

```python
from pydantic import BaseModel, model_validator

class PasswordReset(BaseModel):
    password: str
    confirm_password: str

    @model_validator(mode="after")
    def passwords_must_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self
```

---

## 5. Nested Models

```python
class Address(BaseModel):
    street: str
    city: str
    country: str = "India"

class User(BaseModel):
    name: str
    email: str
    address: Address                    # Nested model
    tags: list[str] = []               # List of strings
    metadata: dict[str, str] = {}      # Dict

# Usage
user = User(
    name="John",
    email="john@example.com",
    address={"street": "123 Main", "city": "Mumbai"}
)

print(user.address.city)    # Mumbai
```

---

## 6. Serialization

### model_dump() — To Dictionary

```python
user = User(name="John", email="john@example.com", age=25)

# Full dump
data = user.model_dump()
# {'name': 'John', 'email': 'john@example.com', 'age': 25, 'is_active': True}

# Exclude fields
data = user.model_dump(exclude={"is_active"})

# Include only specific fields
data = user.model_dump(include={"name", "email"})

# Exclude None values
data = user.model_dump(exclude_none=True)

# Exclude unset (default) values
data = user.model_dump(exclude_unset=True)
```

### model_dump_json() — To JSON String

```python
json_str = user.model_dump_json()
# '{"name":"John","email":"john@example.com",...}'

# Pretty print
json_str = user.model_dump_json(indent=2)
```

### model_validate() — From Dictionary

```python
data = {"name": "John", "email": "john@example.com", "age": 25}
user = User.model_validate(data)

# From JSON string
user = User.model_validate_json('{"name":"John","email":"john@example.com","age":25}')
```

---

## 7. Config & Schema Customization

```python
from pydantic import BaseModel, ConfigDict

class User(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,      # Auto-strip strings
        str_min_length=1,               # No empty strings
        from_attributes=True,           # Allow ORM mode (SQLAlchemy)
        json_schema_extra={
            "examples": [
                {
                    "name": "John",
                    "email": "john@example.com",
                    "age": 25
                }
            ]
        }
    )

    name: str
    email: str
    age: int
```

### `from_attributes=True` — ORM Mode

This is critical for FastAPI + SQLAlchemy integration:

```python
# SQLAlchemy model
class UserDB:
    def __init__(self):
        self.id = 1
        self.name = "John"
        self.email = "john@example.com"

# Pydantic schema with ORM mode
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    name: str
    email: str

# Convert SQLAlchemy object → Pydantic model
db_user = UserDB()
response = UserResponse.model_validate(db_user)
```

---

## 8. Request/Response Pattern (FastAPI Style)

```python
# Schema file: schemas/user.py

class UserBase(BaseModel):
    """Shared fields."""
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr

class UserCreate(UserBase):
    """Fields needed for creation (includes password)."""
    password: str = Field(min_length=8)

class UserUpdate(BaseModel):
    """Fields for update (all optional)."""
    name: str | None = None
    email: EmailStr | None = None

class UserResponse(UserBase):
    """Fields returned in response (includes id, excludes password)."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    is_active: bool
    created_at: datetime

class UserLogin(BaseModel):
    """Login request."""
    email: EmailStr
    password: str
```

### Why This Pattern?

```
UserCreate   → POST /users     (has password)
UserUpdate   → PATCH /users/1  (all fields optional)
UserResponse → GET /users/1    (has id, no password)
UserLogin    → POST /login     (email + password only)
```

**Never return password in response. Never accept id in create request.**

---

## 9. Pydantic Settings (Environment Variables)

```python
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

    database_url: str = Field(alias="DATABASE_URL")
    secret_key: str = Field(alias="SECRET_KEY")
    debug: bool = False
    allowed_origins: list[str] = ["http://localhost:3000"]

# .env file:
# DATABASE_URL=postgresql://user:pass@localhost/db
# SECRET_KEY=super-secret

settings = Settings()
print(settings.database_url)
```

> 🎯 **Interview Q:** How do you manage configuration in FastAPI?  
> **A:** Use `pydantic-settings` with a `Settings` class that reads from environment variables / `.env` files. This gives you type-safe, validated configuration.

---

## 10. Computed Fields

```python
from pydantic import BaseModel, computed_field

class Product(BaseModel):
    name: str
    price: float
    tax_rate: float = 0.18

    @computed_field
    @property
    def price_with_tax(self) -> float:
        return round(self.price * (1 + self.tax_rate), 2)

p = Product(name="Laptop", price=1000)
print(p.price_with_tax)        # 1180.0
print(p.model_dump())          # includes price_with_tax
```

---

## 11. Discriminated Unions

```python
from pydantic import BaseModel
from typing import Literal, Annotated, Union
from pydantic import Discriminator, Tag

class CreditCard(BaseModel):
    type: Literal["credit_card"]
    card_number: str
    cvv: str

class BankTransfer(BaseModel):
    type: Literal["bank_transfer"]
    account_number: str
    ifsc_code: str

class UPI(BaseModel):
    type: Literal["upi"]
    upi_id: str

# FastAPI can automatically determine which model to use
PaymentMethod = CreditCard | BankTransfer | UPI
```

---

## 🧠 Interview Questions — Type Hints & Pydantic

| # | Question | Key Answer |
|---|---|---|
| 1 | What is Pydantic? | Data validation library using Python type hints for runtime validation |
| 2 | Pydantic v1 vs v2? | v2 is 5-50x faster (Rust core), new API (`model_dump` vs `dict`) |
| 3 | `BaseModel` vs `dataclass`? | BaseModel validates at runtime, dataclass doesn't |
| 4 | What is `from_attributes`? | Allows Pydantic to read from ORM objects (SQLAlchemy models) |
| 5 | `model_dump()` vs `model_dump_json()`? | Dict vs JSON string output |
| 6 | How to validate across multiple fields? | `@model_validator(mode="after")` |
| 7 | What is `Field()`? | Add constraints, descriptions, defaults to model fields |
| 8 | How does FastAPI use Pydantic? | Request validation, response serialization, auto docs |
| 9 | Optional vs Default? | Optional allows None, default provides a fallback value |
| 10 | How to handle environment variables? | `pydantic-settings` with `BaseSettings` class |

---

## 🔗 What's Next?

→ [Phase 4: Async Python](../04_Async_Python/theory.md)
