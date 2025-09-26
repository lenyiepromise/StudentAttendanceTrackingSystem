# fix_users.py
import mysql.connector

# ✅ Adjust these settings to match your MySQL config
DB_CONFIG = {
    "host": "localhost",
    "user": "root",       # your MySQL username
    "password": "rootpw", # your MySQL password
    "database": "student_attendance_db"
}

def is_bcrypt_hash(value: str) -> bool:
    """Quick check: valid bcrypt hashes start with $2a$ or $2b$."""
    return value.startswith("$2a$") or value.startswith("$2b$")

def main():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id, username, password_hash FROM users")
    users = cursor.fetchall()

    print("\n🔎 Checking stored users in database...\n")

    invalid_users = []
    for user in users:
        if not user["password_hash"] or not is_bcrypt_hash(user["password_hash"]):
            invalid_users.append(user)

    if not invalid_users:
        print("✅ All users have valid bcrypt password hashes.")
    else:
        print("⚠️ Found users with invalid hashes (need re-registration):")
        for u in invalid_users:
            print(f"  ID={u['id']} | username={u['username']} | password_hash={u['password_hash']}")
        
        print("\n👉 To fix:")
        print("1. Delete them manually in MySQL:")
        print("   DELETE FROM users WHERE id=<ID>;")
        print("2. Re-register them via your API (POST /api/auth/register).")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()