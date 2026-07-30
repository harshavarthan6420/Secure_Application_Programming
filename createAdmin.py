import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

username = input("Enter admin username: ")
display_name = input("Enter admin display name: ")
password = input("Enter admin password: ")

password_hash = generate_password_hash(password)

try:
    cursor.execute(
        "INSERT INTO users (username, display_name, password, is_admin) VALUES (?, ?, ?, ?)",
        (username, display_name, password_hash, 1)
    )
    conn.commit()
    print("✓ Admin account created successfully")
except sqlite3.IntegrityError:
    print("✗ Username already exists")
finally:
    conn.close()
