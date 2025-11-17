#!/usr/bin/env python3
"""
Example vulnerable application for testing the security analyzer.
This file intentionally contains security vulnerabilities for demonstration purposes.
"""

import os
import sqlite3
from flask import Flask, request, render_template_string

app = Flask(__name__)

# VULNERABILITY: Hardcoded credentials
DATABASE_PASSWORD = "admin123"
API_KEY = "sk-1234567890abcdef"

# VULNERABILITY: SQL Injection
@app.route('/user')
def get_user():
    user_id = request.args.get('id')
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    # Vulnerable to SQL injection
    query = f"SELECT * FROM users WHERE id = {user_id}"
    cursor.execute(query)
    result = cursor.fetchone()
    return str(result)

# VULNERABILITY: Command Injection
@app.route('/ping')
def ping_host():
    host = request.args.get('host')
    # Vulnerable to command injection
    result = os.system(f"ping -c 1 {host}")
    return f"Ping result: {result}"

# VULNERABILITY: XSS (Cross-Site Scripting)
@app.route('/greet')
def greet():
    name = request.args.get('name')
    # Vulnerable to XSS
    template = f"<h1>Hello, {name}!</h1>"
    return render_template_string(template)

# VULNERABILITY: Path Traversal
@app.route('/read_file')
def read_file():
    filename = request.args.get('filename')
    # Vulnerable to path traversal
    with open(f"/var/www/uploads/{filename}", 'r') as f:
        return f.read()

# VULNERABILITY: Weak cryptography
def encrypt_password(password):
    import hashlib
    # MD5 is cryptographically broken
    return hashlib.md5(password.encode()).hexdigest()

# VULNERABILITY: Information disclosure in error handling
@app.route('/process')
def process_data():
    try:
        data = request.args.get('data')
        result = eval(data)  # Code injection vulnerability!
        return str(result)
    except Exception as e:
        # Exposing full stack trace
        return str(e)

# VULNERABILITY: No CSRF protection, missing security headers
@app.route('/delete_account', methods=['POST'])
def delete_account():
    user_id = request.form.get('user_id')
    # No authentication or CSRF token verification
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute(f"DELETE FROM users WHERE id = {user_id}")
    conn.commit()
    return "Account deleted"

# VULNERABILITY: Insecure session configuration
app.config['SECRET_KEY'] = 'secret'  # Weak secret key
app.config['SESSION_COOKIE_SECURE'] = False  # Not requiring HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = False  # Accessible via JavaScript

if __name__ == '__main__':
    # VULNERABILITY: Debug mode in production, exposing on all interfaces
    app.run(debug=True, host='0.0.0.0', port=5000)

