"""
CodeGuardian Comprehensive Test File
=====================================
This file intentionally contains security, quality, and performance issues
across multiple categories for testing all CodeGuardian agents.

DO NOT use this code in production — every function here is deliberately flawed.
"""

import os
import sys
import pickle
import yaml
import subprocess
import hashlib
import re
from time import sleep

# ──────────────────────────────────────────────────────────────────────────────
# SECURITY ISSUES
# ──────────────────────────────────────────────────────────────────────────────

# S1 — Hardcoded credentials
DB_PASSWORD = "super_secret_123"
API_KEY = "sk-live-abc123xyz789"
AUTH_TOKEN = "Bearer eyJhbGciOiJIUzI1NiJ9.dG9rZW4"

# S2 — eval / exec (arbitrary code execution)
def unsafe_eval(user_input):
    """Evaluate user-supplied expression — RCE vulnerability."""
    result = eval(user_input)
    return result

def unsafe_exec(code_string):
    """Execute user-supplied code — RCE vulnerability."""
    exec(code_string)

# S3 — Command injection via shell=True
def run_command(user_cmd):
    """Run a shell command built from user input."""
    subprocess.call("ls " + user_cmd, shell=True)
    os.system("grep " + user_cmd + " /etc/passwd")

# S4 — SQL injection via string formatting
def get_user(cursor, username):
    """Fetch user by name — SQL injection via f-string."""
    query = f"SELECT * FROM users WHERE name = '{username}'"
    cursor.execute(query)
    return cursor.fetchone()

def search_products(cursor, term):
    """Search products — SQL injection via .format()."""
    query = "SELECT * FROM products WHERE name LIKE '%{}%'".format(term)
    cursor.execute(query)

# S5 — Insecure deserialization
def load_data(raw_bytes):
    """Load untrusted pickle data — arbitrary code execution."""
    return pickle.loads(raw_bytes)

# S6 — Unsafe YAML loading
def parse_config(yaml_string):
    """Parse YAML without safe loader."""
    return yaml.load(yaml_string)

# S7 — Weak hashing
def hash_password(password):
    """Hash password with MD5 — cryptographically broken."""
    return hashlib.md5(password.encode()).hexdigest()

# S8 — Secret in URL
def call_api():
    url = "https://api.example.com/data?api_key=sk-live-abc123xyz789&token=secret"
    # ... fetch url

# S9 — Assert used for security checks
def verify_admin(user):
    assert user.role == "admin", "Unauthorized"
    return True


# ──────────────────────────────────────────────────────────────────────────────
# QUALITY ISSUES
# ──────────────────────────────────────────────────────────────────────────────

# Q1 — Bare except
def risky_parse(data):
    try:
        return int(data)
    except:
        return None

# Q2 — Wildcard import (would normally be top-level)
# from os import *

# Q3 — Global variable mutation
_CACHE = {}
def add_to_cache(key, value):
    global _CACHE
    _CACHE[key] = value

# Q4 — Print statements in production code
def process_order(order):
    print("Processing order:", order.id)
    print("Amount:", order.total)
    return True

# Q5 — TODO / FIXME comments
# TODO: fix auth bypass vulnerability
# FIXME: this SQL query is not parameterised
# HACK: temporary workaround for race condition

# Q6 — Very long line (> 200 chars)
LONG_CONFIG = {"host": "localhost", "port": 5432, "database": "production", "user": "admin", "password": "changeme", "options": {"sslmode": "require", "connect_timeout": 30, "application_name": "codeguardian", "keepalives": 1, "keepalives_idle": 60}}


# ──────────────────────────────────────────────────────────────────────────────
# PERFORMANCE ISSUES
# ──────────────────────────────────────────────────────────────────────────────

# P1 — range(len()) anti-pattern
def print_items(items):
    """Should use enumerate() instead."""
    for i in range(len(items)):
        print(f"{i}: {items[i]}")

# P2 — String concatenation in loop  O(n²)
def build_report(records):
    """String += in loop is O(n²). Use ''.join() instead."""
    result = ""
    for r in records:
        result += str(r) + "\n"
    return result

# P3 — Nested loops  O(n²) / O(n³)
def find_duplicates(items):
    """O(n²) nested loop — use a set for O(n)."""
    duplicates = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j]:
                duplicates.append(items[i])
    return duplicates

def triple_nested(matrix):
    """O(n³) triple-nested loop — likely optimisable."""
    total = 0
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            for k in range(len(matrix[i][j])):
                total += matrix[i][j][k]
    return total

# P4 — `in` on a list inside a loop  O(n²)
def remove_duplicates_slow(items):
    """Checking `x in list` is O(n); inside a loop → O(n²). Use a set."""
    unique = []
    for item in items:
        if item not in unique:
            unique.append(item)
    return unique

# P5 — Sorting inside a loop  O(n² log n)
def get_top_k_per_group(groups, k):
    """Sorting inside loop is O(m · n log n). Sort once or use heapq."""
    results = {}
    for name, values in groups.items():
        sorted_vals = sorted(values, reverse=True)
        results[name] = sorted_vals[:k]
    return results

# P6 — Repeated computation / no caching
def fibonacci_naive(n):
    """Exponential O(2^n) — use memoisation or iteration."""
    if n <= 1:
        return n
    return fibonacci_naive(n - 1) + fibonacci_naive(n - 2)

# P7 — Reading entire file into memory
def count_lines_in_large_file(path):
    """Reads entire file into memory. Use a generator / line-by-line read."""
    with open(path) as f:
        data = f.read()
    return len(data.split("\n"))

# P8 — Creating objects inside tight loop
def process_records(records):
    """Compiles regex on every iteration — move outside loop."""
    results = []
    for record in records:
        pattern = re.compile(r"\d{3}-\d{4}")
        if pattern.search(record):
            results.append(record)
    return results

# P9 — Using list where set would be O(1)
def has_permission(user_perms, required_perms):
    """Checking membership in a list is O(n). Convert to set for O(1)."""
    for perm in required_perms:
        if perm in user_perms:        # user_perms is a list → O(n) each time
            return True
    return False

# P10 — Blocking sleep in async-capable code
def poll_status(url):
    """time.sleep blocks the thread. Use asyncio.sleep in async code."""
    while True:
        # resp = requests.get(url)
        sleep(5)

# P11 — Quadratic list extension
def merge_lists_slow(lists):
    """Extending by concatenation creates new list each time — O(n²)."""
    merged = []
    for lst in lists:
        merged = merged + lst   # creates a new list each time
    return merged

# P12 — Not using generator for large data
def sum_large_range():
    """Building a full list when a generator suffices wastes memory."""
    big = [x ** 2 for x in range(10_000_000)]
    return sum(big)

# P13 — Redundant dict lookups
def update_counts(words):
    """Multiple dict accesses for same key — use .get() or defaultdict."""
    counts = {}
    for word in words:
        if word in counts:
            counts[word] = counts[word] + 1
        else:
            counts[word] = 1
    return counts

# P14 — Global variable accessed in tight loop
MULTIPLIER = 1.05
def apply_markup(prices):
    """Accessing a global inside a loop is slower than a local reference."""
    global MULTIPLIER
    return [p * MULTIPLIER for p in prices]

# P15 — Map/filter vs list comprehension (style + minor perf)
def get_even_squares(nums):
    """Nested map/filter is harder to read — prefer list comprehension."""
    return list(map(lambda x: x ** 2, filter(lambda x: x % 2 == 0, nums)))

# P16 — No __slots__ on data-heavy class
class Point:
    """Class without __slots__ — each instance carries a dict overhead."""
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

# P17 — Using + to build a path
def make_path(base, folder, filename):
    """String concatenation for paths is fragile. Use pathlib or os.path.join."""
    return base + "/" + folder + "/" + filename

# P18 — Unnecessary deepcopy
import copy
def clone_config(config):
    """copy.deepcopy is slow. Check if a shallow copy or dict spread suffices."""
    return copy.deepcopy(config)


# ──────────────────────────────────────────────────────────────────────────────
# DESIGN-PATTERN & ALGORITHMIC ISSUES
# ──────────────────────────────────────────────────────────────────────────────

# D1 — God class (too many responsibilities)
class ApplicationManager:
    """Anti-pattern: God class handling unrelated concerns."""
    def __init__(self):
        self.db = None
        self.cache = {}
        self.logger = None
        self.mailer = None
        self.users = []
        self.config = {}
        self.session = None
        self.metrics = {}
        self.queue = []
        self.scheduler = None

    def connect_db(self): pass
    def query_db(self, sql): pass
    def cache_get(self, key): pass
    def cache_set(self, key, val): pass
    def send_email(self, to, subj, body): pass
    def log_info(self, msg): pass
    def log_error(self, msg): pass
    def create_user(self, data): pass
    def delete_user(self, uid): pass
    def update_user(self, uid, data): pass
    def start_scheduler(self): pass
    def process_queue(self): pass
    def collect_metrics(self): pass
    def render_template(self, name, ctx): pass
    def handle_request(self, req): pass
    def authenticate(self, token): pass
    def authorise(self, user, perm): pass

# D2 — Deeply nested conditionals / high cyclomatic complexity
def classify_request(req):
    """Deeply nested ifs — refactor with early returns or strategy pattern."""
    if req.get("type") == "http":
        if req.get("method") == "GET":
            if req.get("path", "").startswith("/api"):
                if req.get("auth"):
                    if req.get("version") == "v2":
                        return "api_v2_auth_get"
                    else:
                        return "api_v1_auth_get"
                else:
                    return "api_public_get"
            else:
                return "page_get"
        elif req.get("method") == "POST":
            if req.get("content_type") == "json":
                return "api_json_post"
            else:
                return "form_post"
    return "unknown"

# D3 — Bubble sort (O(n²)) instead of built-in Timsort (O(n log n))
def bubble_sort(arr):
    """O(n²) average & worst case. Use Python's built-in sorted() which is O(n log n)."""
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr

# D4 — Linear search when data is sorted → use bisect
def find_in_sorted(sorted_list, target):
    """O(n) linear search on sorted data. Use bisect for O(log n)."""
    for item in sorted_list:
        if item == target:
            return True
    return False

# D5 — No input validation / no type hints
def divide(a, b):
    return a / b

# D6 — Magic numbers
def calculate_shipping(weight):
    """Magic numbers — use named constants."""
    if weight < 5:
        return weight * 2.5
    elif weight < 20:
        return weight * 1.8 + 3.0
    else:
        return weight * 1.2 + 15.0 + 7.5
