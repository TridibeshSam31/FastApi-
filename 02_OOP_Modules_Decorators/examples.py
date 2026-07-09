"""Phase 2 — OOP, Modules & Decorators: All concepts in ~130 lines"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from functools import wraps

# 1. Class basics — __init__, methods, __repr__, __str__
class User:
    def __init__(self, name: str, age: int):
        self.name, self.age = name, age
    def greet(self) -> str: return f"Hello, I'm {self.name}"
    def __repr__(self): return f"User('{self.name}', {self.age})"
    def __str__(self): return f"{self.name} (age: {self.age})"

u = User("Tridibesh", 20)
print(f"repr: {repr(u)}, str: {u}, greet: {u.greet()}")

# 2. Class vs Instance attributes
class Config:
    app_name = "MyAPI"  # class attr — shared
    def __init__(self, debug: bool):
        self.debug = debug  # instance attr — unique
c1, c2 = Config(True), Config(False)
print(f"Shared: {c1.app_name}, c1.debug={c1.debug}, c2.debug={c2.debug}")

# 3. Inheritance + super()
class Animal:
    def __init__(self, name: str): self.name = name
    def speak(self): return f"{self.name} makes a sound"

class Dog(Animal):
    def speak(self): return f"{self.name} says Woof!"  # override

class Admin(User):
    def __init__(self, name, age, level):
        super().__init__(name, age)  # call parent
        self.level = level

print(f"Dog: {Dog('Rex').speak()}, Admin: {Admin('Boss',35,5).level}")

# 4. MRO (Multiple Inheritance)
class A: 
    def who(self): return "A"
class B(A): 
    def who(self): return "B"
class C(A): 
    def who(self): return "C"
class D(B, C): pass
print(f"MRO: D().who()={D().who()}, order={[c.__name__ for c in D.__mro__]}")

# 5. Dunder methods — __eq__, __lt__, __len__, __call__, __contains__
class Product:
    def __init__(self, name: str, price: float): self.name, self.price = name, price
    def __eq__(self, o): return self.price == o.price
    def __lt__(self, o): return self.price < o.price
    def __len__(self): return len(self.name)
    def __call__(self): return f"Buying {self.name}!"
    def __contains__(self, s): return s.lower() in self.name.lower()

p = Product("Laptop", 999)
print(f"len={len(p)}, call={p()}, 'lap' in p={'lap' in p}, eq={p == Product('X',999)}")

# 6. Properties (getter/setter with validation)
class BankAccount:
    def __init__(self, bal: float): self._bal = bal
    @property
    def balance(self): return self._bal
    @balance.setter
    def balance(self, v):
        if v < 0: raise ValueError("Negative!")
        self._bal = v

acc = BankAccount(1000); acc.balance = 500
print(f"Balance: {acc.balance}")
try: acc.balance = -1
except ValueError as e: print(f"Setter guard: {e}")

# 7. Static & Class methods
class MathUtils:
    PI = 3.14159
    @staticmethod
    def add(a, b): return a + b  # no self/cls
    @classmethod
    def circle_area(cls, r): return cls.PI * r**2  # has cls
print(f"static: {MathUtils.add(3,5)}, classmethod: {MathUtils.circle_area(5):.2f}")

# 8. Abstract Base Class
class Shape(ABC):
    @abstractmethod
    def area(self) -> float: pass

class Rect(Shape):
    def __init__(self, w, h): self.w, self.h = w, h
    def area(self): return self.w * self.h

print(f"Rect area: {Rect(5,3).area()}")
try: Shape()
except TypeError: print("Cannot instantiate abstract class ✓")

# 9. Dataclass
@dataclass
class UserProfile:
    name: str; email: str; age: int
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)

p1 = UserProfile("John", "j@example.com", 25)
p2 = UserProfile("John", "j@example.com", 25)
print(f"Dataclass: {p1}, eq: {p1 == p2}")

# 10. Decorators — basic, with args, stacked
def logger(func):
    @wraps(func)
    def wrapper(*a, **kw):
        print(f"  → {func.__name__} called")
        return func(*a, **kw)
    return wrapper

def repeat(n):  # decorator with args
    def dec(func):
        @wraps(func)
        def wrapper(*a, **kw):
            for _ in range(n): func(*a, **kw)
        return wrapper
    return dec

@logger
def add(a, b): return a + b
print(f"Decorated: {add(3,5)}")

@repeat(3)
def hi(): print("  Hi!", end=" ")
hi(); print()

# 11. Generator (yield, lazy evaluation)
import sys
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b

print(f"Fib: {list(fib(8))}")
print(f"Memory — list: {sys.getsizeof([i**2 for i in range(1000)])} vs gen: {sys.getsizeof(x**2 for x in range(1000))}")

# 12. Context Manager (like FastAPI's Depends with yield)
from contextlib import contextmanager
@contextmanager
def db_session():
    print("  Open DB"); yield {"connected": True}; print("  Close DB")

with db_session() as db: print(f"  Using: {db}")

print("\n✅ All OOP, Modules & Decorators covered!")
