# 📘 Phase 2 — OOP, Modules & Decorators (Deep Dive)

> **Duration:** Day 2–3  
> **Goal:** Master object-oriented Python — the foundation of SQLAlchemy models, Pydantic schemas, and FastAPI dependency injection  
> **Why it matters:** Every FastAPI model, every SQLAlchemy table, every Pydantic schema is a class

---

## 1. Classes & Objects

A class is a blueprint. An object is an instance of that blueprint.

```python
class User:
    def __init__(self, name: str, age: int):
        self.name = name      # Instance attribute
        self.age = age

    def greet(self) -> str:
        return f"Hello, I'm {self.name}"

# Create object
u = User("John", 25)
print(u.greet())        # Hello, I'm John
print(u.name)           # John
```

### `self` Explained

- `self` refers to the **current instance** of the class
- It's like `this` in JavaScript/TypeScript
- Python requires it explicitly as the first parameter of every instance method
- When you call `u.greet()`, Python internally calls `User.greet(u)`

### `__init__` — Constructor

```python
class Product:
    def __init__(self, name: str, price: float):
        self.name = name
        self.price = price
        self.created_at = datetime.now()    # Computed on creation
```

> 🎯 **Interview Q:** What is `__init__`?  
> **A:** It's the **constructor** (initializer). Called automatically when creating an object. It initializes instance attributes. It's NOT the same as `__new__` (which actually creates the object).

---

## 2. Class Attributes vs Instance Attributes

```python
class Config:
    # Class attribute — shared by ALL instances
    app_name = "MyAPI"
    version = "1.0"

    def __init__(self, debug: bool):
        # Instance attribute — unique to each instance
        self.debug = debug

c1 = Config(True)
c2 = Config(False)

print(c1.app_name)    # MyAPI (class attr)
print(c1.debug)       # True  (instance attr)
print(c2.debug)       # False (instance attr)

# Class attribute is shared
Config.app_name = "NewAPI"
print(c1.app_name)    # NewAPI
print(c2.app_name)    # NewAPI
```

> 🎯 **Interview Q:** Difference between class and instance attributes?  
> **A:** Class attributes are shared across all instances (like `static` in Java/TS). Instance attributes (`self.x`) are unique to each object.

---

## 3. Inheritance

```python
class Animal:
    def __init__(self, name: str):
        self.name = name

    def speak(self) -> str:
        return f"{self.name} makes a sound"

class Dog(Animal):
    def bark(self) -> str:
        return f"{self.name} says Woof!"

    # Override parent method
    def speak(self) -> str:
        return f"{self.name} barks loudly"

dog = Dog("Rex")
print(dog.speak())    # Rex barks loudly
print(dog.bark())     # Rex says Woof!
```

### `super()` — Call Parent

```python
class Admin(User):
    def __init__(self, name: str, age: int, level: int):
        super().__init__(name, age)    # Call parent constructor
        self.level = level
```

### Multiple Inheritance (Know for Interviews)

```python
class A:
    def method(self):
        return "A"

class B(A):
    def method(self):
        return "B"

class C(A):
    def method(self):
        return "C"

class D(B, C):
    pass

d = D()
print(d.method())    # "B" — follows MRO (Method Resolution Order)
print(D.__mro__)     # D → B → C → A → object
```

> 🎯 **Interview Q:** What is MRO?  
> **A:** Method Resolution Order — the order Python searches for methods in inheritance chains. Uses C3 linearization. Check with `ClassName.__mro__`.

---

## 4. Dunder (Magic) Methods

Special methods that Python calls implicitly.

```python
class Product:
    def __init__(self, name: str, price: float):
        self.name = name
        self.price = price

    # String representation (for developers)
    def __repr__(self) -> str:
        return f"Product(name='{self.name}', price={self.price})"

    # String representation (for users)
    def __str__(self) -> str:
        return f"{self.name}: ${self.price}"

    # Equality
    def __eq__(self, other) -> bool:
        return self.name == other.name and self.price == other.price

    # Length
    def __len__(self) -> int:
        return len(self.name)

    # Make object callable
    def __call__(self) -> str:
        return f"Buying {self.name}!"

p = Product("Laptop", 999.99)
print(repr(p))       # Product(name='Laptop', price=999.99)
print(str(p))        # Laptop: $999.99
print(len(p))        # 6
print(p())           # Buying Laptop!
print(p == Product("Laptop", 999.99))    # True
```

### Important Dunders for FastAPI/SQLAlchemy

| Method | Purpose | Used In |
|---|---|---|
| `__init__` | Constructor | Everywhere |
| `__repr__` | Debug string | SQLAlchemy models |
| `__str__` | User-friendly string | Logging |
| `__eq__` | Equality check | Testing |
| `__hash__` | Hashability | Dict keys, sets |
| `__tablename__` | SQLAlchemy table name | Models |
| `__call__` | Make callable | Dependency classes |

---

## 5. Properties & Encapsulation

```python
class BankAccount:
    def __init__(self, balance: float):
        self._balance = balance    # Convention: _ = "protected"

    @property
    def balance(self) -> float:
        """Getter — read-only access."""
        return self._balance

    @balance.setter
    def balance(self, value: float):
        """Setter with validation."""
        if value < 0:
            raise ValueError("Balance cannot be negative")
        self._balance = value

account = BankAccount(1000)
print(account.balance)        # 1000 (uses getter)
account.balance = 500         # Uses setter
# account.balance = -100      # ❌ ValueError
```

### Python Naming Conventions

```python
name          # Public
_name         # Protected (convention, not enforced)
__name        # Private (name mangling)
__name__      # Dunder/Magic (Python internal)
```

> 🎯 **Interview Q:** Does Python have true private attributes?  
> **A:** No. `__name` uses name mangling (`_ClassName__name`) but is still accessible. Python follows "we're all adults here" philosophy.

---

## 6. Static & Class Methods

```python
class MathUtils:
    PI = 3.14159

    @staticmethod
    def add(a: int, b: int) -> int:
        """No access to instance or class. Pure utility."""
        return a + b

    @classmethod
    def circle_area(cls, radius: float) -> float:
        """Access to class (cls), not instance."""
        return cls.PI * radius ** 2

# Call without creating instance
MathUtils.add(3, 5)              # 8
MathUtils.circle_area(5)         # 78.54
```

> 🎯 **Interview Q:** `@staticmethod` vs `@classmethod`?  
> - `@staticmethod` — No `self` or `cls`. Pure function inside a class.
> - `@classmethod` — Receives `cls` (the class itself). Can access/modify class state.

---

## 7. Abstract Base Classes

```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        pass

    @abstractmethod
    def perimeter(self) -> float:
        pass

class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)

# shape = Shape()        # ❌ TypeError: Can't instantiate abstract class
rect = Rectangle(5, 3)
print(rect.area())        # 15
```

> Used in SQLAlchemy's `DeclarativeBase`, Pydantic's `BaseModel`.

---

## 8. Dataclasses (Python 3.7+)

```python
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class User:
    name: str
    email: str
    age: int
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)

    def display(self) -> str:
        return f"{self.name} ({self.email})"

u = User("John", "john@example.com", 25)
print(u)              # User(name='John', email='john@example.com', ...)
print(u.display())    # John (john@example.com)

# Auto-generated __eq__
u2 = User("John", "john@example.com", 25)
print(u == u2)        # True
```

> 🎯 **Interview Q:** Dataclass vs regular class?  
> **A:** Dataclass auto-generates `__init__`, `__repr__`, `__eq__`. Perfect for data containers. Pydantic's `BaseModel` is like a super-powered dataclass with validation.

---

## 9. Modules & Imports

### Your Own Modules

```
project/
├── math_utils.py     ← Module
└── main.py           ← Entry point
```

**math_utils.py:**
```python
def add(a, b):
    return a + b

def multiply(a, b):
    return a * b

PI = 3.14159
```

**main.py:**
```python
# Import specific items
from math_utils import add, PI

# Import entire module
import math_utils
math_utils.multiply(3, 4)

# Import with alias
import math_utils as mu
mu.add(1, 2)

# Import everything (avoid in production)
from math_utils import *
```

### `__name__` Guard

```python
# This code only runs when the file is executed directly
# Not when it's imported as a module
if __name__ == "__main__":
    print("Running directly")
```

### Package Structure

```
app/
├── __init__.py          ← Makes it a package
├── models/
│   ├── __init__.py
│   └── user.py
├── services/
│   ├── __init__.py
│   └── auth_service.py
└── main.py
```

```python
# From main.py
from app.models.user import User
from app.services.auth_service import AuthService
```

> 🎯 **Interview Q:** What is `__init__.py`?  
> **A:** It marks a directory as a Python package. Can be empty or contain package-level exports. In Python 3.3+, it's optional for "namespace packages" but still best practice.

---

## 10. Decorators (Critical for FastAPI)

### Understanding Decorators Step by Step

A decorator is a function that **takes a function** and **returns a modified function**.

```python
# Step 1: Functions are first-class objects
def greet():
    return "Hello"

# Functions can be passed as arguments
def call_func(func):
    return func()

print(call_func(greet))    # Hello
```

```python
# Step 2: Functions can return functions
def multiplier(factor):
    def multiply(number):
        return number * factor
    return multiply

double = multiplier(2)
triple = multiplier(3)
print(double(5))    # 10
print(triple(5))    # 15
```

```python
# Step 3: The decorator pattern
def timer(func):
    def wrapper(*args, **kwargs):
        import time
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} took {end - start:.4f}s")
        return result
    return wrapper

@timer
def slow_function():
    import time
    time.sleep(0.1)
    return "Done"

slow_function()    # slow_function took 0.1002s
```

### How `@decorator` Syntax Works

```python
@timer
def hello():
    print("Hello")

# Is EXACTLY the same as:
def hello():
    print("Hello")
hello = timer(hello)
```

### Decorator with Arguments

```python
def repeat(times: int):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(3)
def say_hello():
    print("Hello!")

say_hello()
# Hello!
# Hello!
# Hello!
```

### Preserving Function Metadata

```python
from functools import wraps

def my_decorator(func):
    @wraps(func)           # Preserves __name__, __doc__, etc.
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper
```

### FastAPI Uses Decorators Everywhere

```python
# These are ALL decorators:
@app.get("/")              # Route decorator
@app.post("/users")        # Route decorator
@router.get("/items")      # Router decorator
@property                   # Property decorator
@staticmethod              # Static method decorator
@abstractmethod            # ABC decorator
```

> 🎯 **Interview Q:** How does `@app.get("/")` work in FastAPI?  
> **A:** `app.get("/")` returns a decorator function. That decorator registers your route handler function in FastAPI's internal routing table. When a GET request hits "/", FastAPI calls your function.

---

## 11. Generators (Know for Interviews)

```python
# Regular function — stores all values in memory
def get_squares_list(n):
    result = []
    for i in range(n):
        result.append(i ** 2)
    return result

# Generator — yields one value at a time (lazy)
def get_squares_gen(n):
    for i in range(n):
        yield i ** 2

# Memory comparison
import sys
list_result = get_squares_list(1000)
gen_result = get_squares_gen(1000)

print(sys.getsizeof(list_result))     # ~9000 bytes
print(sys.getsizeof(gen_result))      # ~200 bytes (just the generator object)

# Usage
for sq in get_squares_gen(5):
    print(sq)    # 0, 1, 4, 9, 16
```

### Generator Expressions

```python
# List comprehension → creates full list
squares_list = [x**2 for x in range(1000000)]

# Generator expression → lazy evaluation
squares_gen = (x**2 for x in range(1000000))
```

> 🎯 **Why important for FastAPI?**  
> FastAPI's `Depends()` with `yield` uses the generator protocol. The `yield` keyword in a dependency function creates a generator that FastAPI manages.

---

## 12. Context Managers

```python
# Using built-in context manager
with open("file.txt", "w") as f:
    f.write("hello")
# File auto-closed here

# Custom context manager using class
class DatabaseConnection:
    def __enter__(self):
        print("Opening connection")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        print("Closing connection")

    def query(self, sql):
        print(f"Executing: {sql}")

with DatabaseConnection() as db:
    db.query("SELECT * FROM users")
# Output:
# Opening connection
# Executing: SELECT * FROM users
# Closing connection

# Context manager using contextlib
from contextlib import contextmanager

@contextmanager
def managed_resource():
    print("Acquiring resource")
    yield "resource"
    print("Releasing resource")

with managed_resource() as r:
    print(f"Using {r}")
```

> 🎯 **FastAPI Connection:**  
> Database session management in FastAPI uses exactly this pattern with `yield`:
> ```python
> def get_db():
>     db = SessionLocal()
>     try:
>         yield db
>     finally:
>         db.close()
> ```

---

## 🧠 Interview Questions — OOP & Advanced Python

| # | Question | Key Answer |
|---|---|---|
| 1 | 4 pillars of OOP? | Encapsulation, Inheritance, Polymorphism, Abstraction |
| 2 | `self` in Python? | Reference to the current instance (like `this` in JS) |
| 3 | `@staticmethod` vs `@classmethod`? | Static has no access to class/instance. Classmethod gets `cls` |
| 4 | What is MRO? | Method Resolution Order — search order for inherited methods |
| 5 | What is a decorator? | A function that takes a function and returns a modified function |
| 6 | Generator vs Iterator? | Generator uses `yield`, is a special kind of iterator |
| 7 | What is `yield`? | Pauses function, returns value, resumes on next call |
| 8 | Dataclass vs regular class? | Auto-generates `__init__`, `__repr__`, `__eq__` |
| 9 | Abstract class vs Interface? | Python uses ABC. No interfaces, but Protocol (PEP 544) exists |
| 10 | What is `__init__.py`? | Marks directory as Python package |
| 11 | Multiple inheritance issues? | Diamond problem — resolved by MRO (C3 linearization) |
| 12 | What is monkey patching? | Modifying classes/modules at runtime |

---

## 🔗 What's Next?

→ [Phase 3: Type Hints & Pydantic](../03_Type_Hints_Pydantic/theory.md)
