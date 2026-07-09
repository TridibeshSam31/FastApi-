"""Phase 1 — Python Fundamentals: All concepts in ~120 lines"""

# Variables & Types
name, age, height, is_active = "Tridibesh", 20, 5.9, True
print(f"{name}, {age}, {type(name).__name__}, isinstance: {isinstance(age, int)}")

# Type Conversion & Truthy/Falsy
print(f"int('42')={int('42')}, bool(0)={bool(0)}, bool('')={bool('')}, bool([])={bool([])}")

# Operators
a, b = 10, 3
print(f"/ ={a/b:.2f}, // ={a//b}, ** ={a**b}, % ={a%b}")

# Identity vs Equality
x, y = [1,2], [1,2]
print(f"x==y: {x==y}, x is y: {x is y}")  # True, False

# Conditionals + Ternary
status = "Adult" if age >= 18 else "Child"
print(f"Status: {status}")

# Loops — range, enumerate, break, continue
for i in range(0, 10, 3): print(i, end=" ")
print()
for idx, v in enumerate(["a","b","c"]): print(f"{idx}:{v}", end=" ")
print()

# Functions — default, *args, **kwargs, multiple return
def greet(name="Guest"): return f"Hello, {name}!"
def flex(*args, **kwargs): return args, kwargs
def multi(): return 1, 2, 3
a, b, c = multi()
print(greet(), flex(1, 2, x=10), f"multi: {a},{b},{c}")

# List
nums = [1,2,3]; nums.append(4); nums.pop()
print(f"List: {nums}, slice: {nums[1:]}, sorted: {sorted(nums, reverse=True)}")

# Tuple (immutable)
point = (10, 20); x, y = point
print(f"Tuple: {point}, unpacked: x={x}")

# Set
s = {1,2,3,3}; a_s, b_s = {1,2,3}, {3,4,5}
print(f"Set: {s}, union: {a_s|b_s}, intersection: {a_s&b_s}")

# Dictionary
user = {"name": "John", "age": 20}
user["email"] = "john@gmail.com"
print(f"Dict: {user}, keys: {list(user.keys())}, get: {user.get('phone','N/A')}")
for k, v in user.items(): print(f"  {k}: {v}")

# List/Dict/Set Comprehension
evens = [i for i in range(20) if i%2==0]
squares = {x: x**2 for x in range(5)}
lengths = {len(w) for w in ["hi","hello","hey"]}
flat = [n for row in [[1,2],[3,4]] for n in row]
print(f"Evens: {evens[:5]}..., Squares: {squares}, Lengths: {lengths}, Flat: {flat}")

# Lambda + sorted/filter/map
users = [{"name":"Charlie","age":30}, {"name":"Alice","age":25}]
print(f"Sorted: {sorted(users, key=lambda u: u['age'])}")
print(f"Filter: {list(filter(lambda u: u['age']>=28, users))}")
print(f"Map: {list(map(lambda u: u['name'].upper(), users))}")

# String Methods
s = "  Hello, World!  "
print(f"strip='{s.strip()}', split={s.split(',')}, find={s.find('World')}")
print(f"join={'|'.join(['a','b','c'])}, replace={s.replace('World','Python').strip()}")

# Error Handling + Custom Exception
class NotFoundError(Exception):
    def __init__(self, id): super().__init__(f"ID {id} not found")

try: raise NotFoundError(42)
except NotFoundError as e: print(f"Custom: {e}")

try: x = 10/0
except ZeroDivisionError as e: print(f"Caught: {e}")
finally: print("Finally runs")

# File Handling
import os
with open("_test.txt","w") as f: f.write("Hello\nWorld")
with open("_test.txt","r") as f: print(f"File: {f.read()}")
os.remove("_test.txt")

# Unpacking & Spread
first, *rest = [1,2,3,4,5]
config = {**{"host":"localhost"}, "debug": True}
print(f"Star unpack: first={first}, rest={rest}, spread={config}")

# Builtins — zip, any, all, enumerate
print(f"zip: {dict(zip(['a','b'],[1,2]))}, any: {any([0,False,1])}, all: {all([1,True,1])}")

print("\n✅ All Python Fundamentals covered!")
