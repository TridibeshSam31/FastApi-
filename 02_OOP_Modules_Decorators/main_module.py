"""
main_module.py — Demonstrates importing from modules
Run: python main_module.py
"""

# Method 1: Import specific items
from math_utils import add, PI

print(f"add(10, 20) = {add(10, 20)}")
print(f"PI = {PI}")

# Method 2: Import entire module
import math_utils

print(f"multiply(3, 4) = {math_utils.multiply(3, 4)}")
print(f"E = {math_utils.E}")

# Method 3: Import with alias
import math_utils as mu

print(f"divide(10, 3) = {mu.divide(10, 3):.4f}")
print(f"subtract(10, 3) = {mu.subtract(10, 3)}")
