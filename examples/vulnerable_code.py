"""
Example vulnerable Python code for testing CodeGuardian
This file intentionally contains security vulnerabilities
"""

import os
import sqlite3


# VULNERABILITY 1: SQL Injection
def get_user_by_id(user_id):
    """Vulnerable to SQL injection"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # DANGEROUS: User input directly in query
    query = f"SELECT * FROM users WHERE id = {user_id}"
    cursor.execute(query)
    
    return cursor.fetchone()


# VULNERABILITY 2: Hardcoded password
def connect_to_database():
    """Contains hardcoded credentials"""
    username = "admin"
    password = "SuperSecret123!"  # DANGEROUS: Hardcoded password
    
    return f"postgresql://{username}:{password}@localhost/mydb"


# VULNERABILITY 3: Using exec() with user input
def execute_user_code(code_string):
    """Arbitrary code execution vulnerability"""
    # DANGEROUS: exec with user input
    exec(code_string)


# VULNERABILITY 4: Insecure random number generation
def generate_token():
    """Using weak random number generator"""
    import random
    
    # DANGEROUS: Not cryptographically secure
    token = ''.join(random.choice('0123456789abcdef') for _ in range(32))
    return token


# VULNERABILITY 5: Path traversal
def read_user_file(filename):
    """Vulnerable to path traversal"""
    # DANGEROUS: No path validation
    with open(f"/var/data/{filename}", 'r') as f:
        return f.read()


# VULNERABILITY 6: Command injection
def ping_host(hostname):
    """Vulnerable to command injection"""
    # DANGEROUS: User input in shell command
    os.system(f"ping -c 1 {hostname}")


# VULNERABILITY 7: Weak cryptography
def encrypt_password(password):
    """Using weak encryption"""
    import hashlib
    
    # DANGEROUS: MD5 is cryptographically broken
    return hashlib.md5(password.encode()).hexdigest()


if __name__ == "__main__":
    # Test the vulnerable functions
    print("Testing vulnerable code...")
    
    # This would be exploitable:
    # get_user_by_id("1 OR 1=1")  # SQL injection
    # execute_user_code("import os; os.system('rm -rf /')")  # RCE
    # ping_host("localhost; rm -rf /")  # Command injection
