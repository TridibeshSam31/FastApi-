# 📘 Phase 1 — Python Fundamentals (Deep Dive)

> **Duration:** Day 1–2  
> **Goal:** Master every Python building block that FastAPI depends on  
> **Mindset:** Think like a backend engineer, not a student

---

## 1. Variables & Data Types

Python is **dynamically typed** — you don't declare types explicitly (unlike TypeScript).

```python
name = "Tridibesh"      # str
age = 20                 # int
height = 5.9             # float
is_student = True        # bool
nothing = None           # NoneType (equivalent to null/undefined in JS)
```

### 🔍 Interview Insight

> **Q: Is Python strongly typed or weakly typed?**  
> **A:** Python is **strongly typed** but **dynamically typed**.
> - **Strongly typed** → `"5" + 5` throws `TypeError` (unlike JS which gives `"55"`)
> - **Dynamically typed** → Variable types are determined at runtime, not compile-time

### Type Checking at Runtime

```python
x = 10
print(type(x))        # <class 'int'>

x = "hello"
print(type(x))        # <class 'str'>

print(isinstance(x, str))   # True
```

---

## 2. Printing & String Formatting

### Basic Print

```python
print("Hello, World!")
```

### f-strings (Python 3.6+) — The Only Way You Should Format

```python
name = "Tridibesh"
age = 20

# f-string (recommended)
print(f"My name is {name} and I am {age} years old")

# Expression inside f-string
print(f"Next year I'll be {age + 1}")

# Formatting numbers
pi = 3.14159
print(f"Pi is approximately {pi:.2f}")    # Pi is approximately 3.14

# Dictionary access in f-string
user = {"name": "John"}
print(f"User: {user['name']}")
```

### Other Formatting Methods (Know for Interviews)

```python
# .format() — Older style
print("Hello {}".format(name))

# % formatting — Legacy (avoid in new code)
print("Hello %s" % name)
```

> 💡 **Rule:** Always use f-strings in modern Python.

---

## 3. Input

```python
name = input("Enter your name: ")    # Always returns str
print(f"Hello, {name}")
```

---

## 4. Type Conversion (Casting)

```python
age = int(input("Enter age: "))         # str → int
price = float(input("Enter price: "))   # str → float
num_str = str(42)                        # int → str
flag = bool(1)                           # int → bool (True)
```

### Truthy / Falsy in Python

```python
# Falsy values
bool(0)        # False
bool("")       # False
bool([])       # False
bool({})       # False
bool(None)     # False

# Everything else is Truthy
bool(1)        # True
bool("hello")  # True
bool([1, 2])   # True
```

> 🎯 **Interview Q:** What are all the falsy values in Python?  
> **A:** `0`, `0.0`, `""`, `[]`, `()`, `{}`, `set()`, `None`, `False`

---

## 5. Operators

### Arithmetic

```python
a, b = 10, 3

a + b     # 13    Addition
a - b     # 7     Subtraction
a * b     # 30    Multiplication
a / b     # 3.33  Division (always returns float)
a % b     # 1     Modulus
a ** b    # 1000  Power (2**5 = 32)
a // b    # 3     Floor division (integer division)
```

> 🎯 **Key Difference from JS:**  
> - `/` always returns float in Python: `10 / 2 = 5.0`  
> - `//` gives integer division: `7 // 2 = 3`

### Comparison

```python
==    # Equal
!=    # Not equal
>     # Greater
<     # Less
>=    # Greater or equal
<=    # Less or equal
```

### Logical

```python
# Python uses words, not symbols
and   # (JS: &&)
or    # (JS: ||)
not   # (JS: !)

# Example
age = 20
if age >= 18 and age <= 65:
    print("Working age")
```

### Identity & Membership

```python
# Identity (checks object identity, not value)
x = [1, 2]
y = [1, 2]
x is y       # False (different objects in memory)
x == y       # True  (same value)

# Membership
3 in [1, 2, 3]       # True
"a" in "apple"       # True
"x" not in [1, 2]    # True
```

> 🎯 **Interview Q:** Difference between `==` and `is`?  
> - `==` compares **values**  
> - `is` compares **memory addresses** (object identity)  
> - For small integers (-5 to 256), Python caches them, so `is` may return True unexpectedly

---

## 6. Conditionals

```python
age = 20

if age >= 18:
    print("Adult")
elif age == 17:
    print("Almost")
else:
    print("Child")
```

### Ternary (Inline If)

```python
# Python
status = "Adult" if age >= 18 else "Child"

# Equivalent JS: const status = age >= 18 ? "Adult" : "Child"
```

> ⚠️ **Python uses indentation as syntax.** No curly braces. 4 spaces = 1 indent level.

---

## 7. Loops

### For Loop

```python
# range(stop) — 0 to stop-1
for i in range(5):
    print(i)           # 0, 1, 2, 3, 4

# range(start, stop)
for i in range(1, 10):
    print(i)           # 1 to 9

# range(start, stop, step)
for i in range(1, 10, 2):
    print(i)           # 1, 3, 5, 7, 9

# Iterate over a list
fruits = ["apple", "banana", "cherry"]
for fruit in fruits:
    print(fruit)

# With index — enumerate()
for index, fruit in enumerate(fruits):
    print(f"{index}: {fruit}")
```

### While Loop

```python
i = 0
while i < 5:
    print(i)
    i += 1
```

### Loop Control

```python
# break — exit loop
for i in range(10):
    if i == 5:
        break
    print(i)         # 0, 1, 2, 3, 4

# continue — skip iteration
for i in range(10):
    if i % 2 == 0:
        continue
    print(i)         # 1, 3, 5, 7, 9

# else on loop (unique to Python)
for i in range(5):
    if i == 10:
        break
else:
    print("Loop completed without break")    # This runs
```

> 🎯 **Interview Q:** What does `else` on a `for` loop do?  
> **A:** The `else` block runs only if the loop completes **without hitting `break`**.

---

## 8. Functions

### Basic

```python
def greet(name):
    print(f"Hello, {name}!")

greet("Tridibesh")
```

### Return Values

```python
def add(a, b):
    return a + b

result = add(3, 5)    # 8
```

### Default Arguments

```python
def greet(name="Guest"):
    print(f"Hello, {name}!")

greet()                # Hello, Guest!
greet("Tridibesh")     # Hello, Tridibesh!
```

### Multiple Return Values

```python
def get_user():
    return "John", 25

name, age = get_user()     # Tuple unpacking
```

### `*args` and `**kwargs`

```python
# *args — Variable positional arguments (tuple)
def add(*args):
    return sum(args)

add(1, 2, 3, 4)         # 10

# **kwargs — Variable keyword arguments (dict)
def create_user(**kwargs):
    print(kwargs)

create_user(name="John", age=20)
# Output: {'name': 'John', 'age': 20}

# Combined
def func(a, b, *args, **kwargs):
    print(a, b, args, kwargs)

func(1, 2, 3, 4, x=10, y=20)
# Output: 1 2 (3, 4) {'x': 10, 'y': 20}
```

> 🎯 **Interview Favorite:** `*args` and `**kwargs` — always asked.  
> Order of parameters: `def f(positional, *args, keyword_only, **kwargs)`

---

## 9. Data Structures

### List (≈ JS Array)

```python
nums = [1, 2, 3, 4, 5]

# Access
nums[0]          # 1
nums[-1]         # 5 (last element)
nums[1:3]        # [2, 3] (slicing)

# Modify
nums.append(6)          # Add to end
nums.insert(0, 0)       # Insert at index
nums.pop()              # Remove last
nums.pop(0)             # Remove at index
nums.remove(3)          # Remove by value
nums.extend([7, 8])     # Merge lists

# Useful methods
len(nums)               # Length
sorted(nums)            # Returns new sorted list
nums.sort()             # Sorts in-place
nums.reverse()          # Reverse in-place
nums.index(2)           # Find index of value
nums.count(2)           # Count occurrences
```

### Tuple (Immutable List)

```python
point = (10, 20)
x, y = point            # Unpacking

# Cannot modify
# point[0] = 100        # ❌ TypeError

# Use case: function returns, dictionary keys, constants
```

> 🎯 **Interview Q:** When to use Tuple vs List?  
> **A:** Use tuples for **immutable, fixed collections** (coordinates, DB rows, dict keys).  
> Tuples are faster and use less memory than lists.

### Set (Unique Values, Unordered)

```python
nums = {1, 2, 3, 3, 3}     # {1, 2, 3}

nums.add(4)
nums.discard(2)              # Remove (no error if missing)

# Set operations
a = {1, 2, 3}
b = {3, 4, 5}

a | b         # Union:        {1, 2, 3, 4, 5}
a & b         # Intersection: {3}
a - b         # Difference:   {1, 2}
a ^ b         # Symmetric:    {1, 2, 4, 5}
```

### Dictionary (≈ JS Object)

```python
user = {
    "name": "John",
    "age": 20,
    "email": "john@gmail.com"
}

# Access
user["name"]                    # "John"
user.get("phone", "N/A")       # "N/A" (safe access with default)

# Modify
user["age"] = 25                # Update
user["phone"] = "1234"          # Add new key
del user["phone"]               # Delete key

# Methods
user.keys()                     # dict_keys(['name', 'age', 'email'])
user.values()                   # dict_values(['John', 20, ...])
user.items()                    # dict_items([('name', 'John'), ...])

# Loop
for key, value in user.items():
    print(f"{key}: {value}")

# Check existence
if "name" in user:
    print("Name exists")

# Merge (Python 3.9+)
defaults = {"theme": "dark"}
settings = {**defaults, **user}      # Spread operator equivalent
```

---

## 10. List Comprehension — Python's Superpower

```python
# Traditional
nums = []
for i in range(10):
    nums.append(i)

# List comprehension (one line)
nums = [i for i in range(10)]

# With condition
evens = [i for i in range(20) if i % 2 == 0]

# With transformation
squares = [x**2 for x in range(10)]

# Nested
matrix = [[j for j in range(3)] for i in range(3)]

# Dict comprehension
squared = {x: x**2 for x in range(5)}
# {0: 0, 1: 1, 2: 4, 3: 9, 4: 16}

# Set comprehension
unique_lengths = {len(word) for word in ["hi", "hello", "hey"]}
# {2, 3, 5}
```

> 🎯 **Interview Q:** Write a one-liner to get all even numbers from 1-100.  
> **A:** `evens = [x for x in range(1, 101) if x % 2 == 0]`

---

## 11. Lambda Functions (≈ JS Arrow Functions)

```python
# JS:    const add = (a, b) => a + b
# Python:
add = lambda a, b: a + b
add(3, 5)    # 8

# With built-in functions
users = [
    {"name": "Charlie", "age": 30},
    {"name": "Alice", "age": 25},
    {"name": "Bob", "age": 28},
]

# Sort by age
sorted_users = sorted(users, key=lambda u: u["age"])

# Filter
adults = list(filter(lambda u: u["age"] >= 28, users))

# Map
names = list(map(lambda u: u["name"], users))
```

---

## 12. String Methods (Common in Interviews)

```python
s = "  Hello, World!  "

s.strip()           # "Hello, World!"  (trim)
s.lower()           # "  hello, world!  "
s.upper()           # "  HELLO, WORLD!  "
s.replace("World", "Python")
s.split(",")        # ['  Hello', ' World!  ']
",".join(["a", "b", "c"])    # "a,b,c"
s.startswith("  He")         # True
s.endswith("!  ")            # True
s.find("World")              # 9 (index)
s.count("l")                 # 3
"hello123".isalnum()         # True
"hello".isalpha()            # True
"123".isdigit()              # True
```

---

## 13. Error Handling

```python
try:
    x = 10 / 0
except ZeroDivisionError as e:
    print(f"Math error: {e}")
except ValueError as e:
    print(f"Value error: {e}")
except Exception as e:
    print(f"Unknown error: {e}")
else:
    print("No error occurred")      # Runs if NO exception
finally:
    print("Always runs")            # Cleanup code
```

### Raising Exceptions

```python
def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
```

### Custom Exceptions

```python
class UserNotFoundError(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id
        super().__init__(f"User {user_id} not found")

# Usage
raise UserNotFoundError(42)
```

> 🎯 **Interview Q:** Difference between `except Exception` and bare `except`?  
> **A:** `except Exception` catches all standard exceptions but not `SystemExit`, `KeyboardInterrupt`.  
> Bare `except:` catches everything including system signals — **never use it**.

---

## 14. File Handling

```python
# Read
with open("test.txt", "r") as file:
    data = file.read()           # Entire file
    # OR
    lines = file.readlines()     # List of lines

# Write (overwrites)
with open("test.txt", "w") as file:
    file.write("Hello, World!\n")

# Append
with open("test.txt", "a") as file:
    file.write("New line\n")

# Read line by line (memory efficient)
with open("test.txt", "r") as file:
    for line in file:
        print(line.strip())
```

> 💡 **Why `with`?** It auto-closes the file even if an exception occurs. Like `try-finally` but cleaner.

---

## 15. Unpacking & Spread

```python
# Tuple unpacking
a, b, c = (1, 2, 3)

# Star unpacking
first, *rest = [1, 2, 3, 4, 5]
# first = 1, rest = [2, 3, 4, 5]

# Dict unpacking (spread)
base = {"host": "localhost", "port": 8000}
config = {**base, "debug": True}
# {'host': 'localhost', 'port': 8000, 'debug': True}

# Function argument unpacking
def greet(name, age):
    print(f"{name} is {age}")

data = {"name": "John", "age": 20}
greet(**data)    # John is 20
```

---

## 16. Useful Built-in Functions

```python
# zip — Combine iterables
names = ["Alice", "Bob"]
ages = [25, 30]
combined = list(zip(names, ages))    # [('Alice', 25), ('Bob', 30)]

# enumerate — Index + Value
for i, name in enumerate(names):
    print(f"{i}: {name}")

# any / all
any([False, False, True])    # True  (at least one True)
all([True, True, False])     # False (all must be True)

# min / max / sum
min([3, 1, 2])    # 1
max([3, 1, 2])    # 3
sum([1, 2, 3])    # 6

# map / filter
squared = list(map(lambda x: x**2, [1, 2, 3]))      # [1, 4, 9]
evens = list(filter(lambda x: x % 2 == 0, [1, 2, 3, 4]))  # [2, 4]
```

---

## 🧠 Interview Questions — Python Fundamentals

| # | Question | Key Answer |
|---|---|---|
| 1 | Mutable vs Immutable? | List, Dict, Set = Mutable. Tuple, String, Int = Immutable |
| 2 | `is` vs `==`? | `is` checks identity (memory), `==` checks value |
| 3 | List vs Tuple? | List = mutable, Tuple = immutable + faster |
| 4 | Deep copy vs Shallow copy? | Shallow copies references, Deep copies everything |
| 5 | `*args` vs `**kwargs`? | `*args` = tuple of positional, `**kwargs` = dict of keyword |
| 6 | List comprehension vs map()? | Comprehension is more Pythonic and readable |
| 7 | GIL? | Global Interpreter Lock — only one thread runs Python at a time |
| 8 | Generators vs Lists? | Generators are lazy, produce values one at a time (memory efficient) |
| 9 | What are falsy values? | `0`, `""`, `[]`, `{}`, `()`, `set()`, `None`, `False` |
| 10 | `with` statement? | Context manager — auto-handles resource cleanup |

---

## 🔗 What's Next?

→ [Phase 2: OOP, Modules & Decorators](../02_OOP_Modules_Decorators/theory.md)
