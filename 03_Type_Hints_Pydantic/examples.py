"""Phase 3 — Type Hints & Pydantic v2: All concepts in ~130 lines"""
# pip install pydantic pydantic-settings

from datetime import datetime
from enum import Enum
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError, computed_field, field_validator, model_validator

# 1. Type Hints
name: str = "Tridibesh"
names: list[str] = ["Alice", "Bob"]
scores: dict[str, int] = {"Alice": 95}
nickname: str | None = None  # Optional
def add(a: int, b: int) -> int: return a + b
print(f"Hints: {add(3,5)}, optional={nickname}")

# 2. Basic Pydantic Model
class User(BaseModel):
    name: str
    email: str
    age: int
    is_active: bool = True

user = User(name="John", email="john@example.com", age=25)
print(f"Model: {user.model_dump()}")
user2 = User(name="Alice", email="a@b.com", age="30")  # coerces str→int
print(f"Coerced: age={user2.age} type={type(user2.age).__name__}")

try: User(name="Bad", email="b@c.com", age="not_number")
except ValidationError as e: print(f"Validation: {e.error_count()} error(s)")

# 3. Field Constraints
class Product(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: float = Field(gt=0)
    quantity: int = Field(ge=0, le=10000)
    sku: str = Field(pattern=r"^[A-Z]{3}-\d{4}$")

p = Product(name="Laptop", price=999.99, quantity=50, sku="LAP-1234")
print(f"Product: {p.model_dump()}")
try: Product(name="A", price=-10, quantity=5, sku="bad")
except ValidationError as e: print(f"Field errors: {[err['loc'][0] for err in e.errors()]}")

# 4. Custom Validators
class UserCreate(BaseModel):
    name: str; email: str; password: str
    @field_validator("name")
    @classmethod
    def capitalize(cls, v): 
        if not v[0].isupper(): raise ValueError("Must start uppercase")
        return v.strip()
    @field_validator("email")
    @classmethod
    def lowercase_email(cls, v): return v.lower().strip()

u = UserCreate(name="John", email="JOHN@EXAMPLE.COM", password="secret123")
print(f"Validated: name={u.name}, email={u.email}")

# 5. Model Validator (cross-field)
class PasswordReset(BaseModel):
    password: str = Field(min_length=8)
    confirm: str
    @model_validator(mode="after")
    def match(self):
        if self.password != self.confirm: raise ValueError("Passwords don't match!")
        return self

PasswordReset(password="secret123", confirm="secret123")
try: PasswordReset(password="secret123", confirm="different")
except ValidationError as e: print(f"Cross-field: {e.errors()[0]['msg']}")

# 6. Nested Models
class Address(BaseModel):
    city: str; country: str = "India"

class Profile(BaseModel):
    name: str; address: Address; tags: list[str] = []

prof = Profile(name="Tridibesh", address={"city": "Mumbai"}, tags=["dev"])
print(f"Nested: city={prof.address.city}, tags={prof.tags}")

# 7. Serialization
print(f"Dump: {prof.model_dump()}")
print(f"Include: {prof.model_dump(include={'name','tags'})}")
print(f"JSON: {prof.model_dump_json()}")
restored = Profile.model_validate({"name":"X", "address":{"city":"Delhi"}})
print(f"From dict: {restored.name}")

# 8. ORM Mode (from_attributes) — for SQLAlchemy
class FakeORM:
    def __init__(self): self.id, self.name, self.email = 1, "John", "j@b.com"

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int; name: str; email: str

resp = UserResponse.model_validate(FakeORM())
print(f"ORM mode: {resp.model_dump()}")

# 9. Request/Response Pattern (FastAPI style)
class UserBase(BaseModel):
    name: str = Field(min_length=2); email: str

class UserCreateSchema(UserBase):
    password: str = Field(min_length=8)  # POST — has password

class UserUpdateSchema(BaseModel):
    name: str | None = None; email: str | None = None  # PATCH — all optional

class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: int; is_active: bool = True  # GET — has id, NO password

print(f"Create: {UserCreateSchema(name='Jo', email='j@b.com', password='secret123').model_dump()}")
print(f"Update: {UserUpdateSchema(name='Updated').model_dump(exclude_none=True)}")

# 10. Computed Fields
class Invoice(BaseModel):
    price: float; qty: int; tax: float = 0.18
    @computed_field
    @property
    def total(self) -> float: return round(self.price * self.qty * (1 + self.tax), 2)

print(f"Computed: {Invoice(price=100, qty=3).total}")

# 11. Enums & Literals
class Status(str, Enum):
    ACTIVE = "active"; BANNED = "banned"

class Order(BaseModel):
    status: Status = Status.ACTIVE
    priority: Literal["low", "medium", "high"] = "medium"

print(f"Enum: {Order(status='banned', priority='high').model_dump()}")

print("\n✅ All Type Hints & Pydantic covered!")
