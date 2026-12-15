
from getpass import getpass

from werkzeug.security import generate_password_hash
from db import get_db_connection

print("===== STUDENT STUDY HUB - ADMIN CREATION =====")

name = input("Enter admin name: ").strip()
email = input("Enter existing admin email: ").strip().lower()

password = getpass("Enter your existing admin password: ")
confirm_password = getpass("Confirm admin password: ")

if not name or not email or not password:
    print("All fields are required.")
    exit()

if password != confirm_password:
    print("Passwords do not match.")
    exit()

try:
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT user_id FROM app_users WHERE email = %s",
        (email,)
    )

    existing_admin = cursor.fetchone()

    if existing_admin:
        print("This email already exists.")
    else:
        hashed_password = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO app_users
            (name, email, password, role)
            VALUES (%s, %s, %s, %s)
            RETURNING user_id
            """,
            (name, email, hashed_password, "admin")
        )

        admin_id = cursor.fetchone()[0]
        connection.commit()

        print("Admin account created successfully!")
        print("Admin ID:", admin_id)
        print("Admin Email:", email)
        print("Admin Role: admin")

except Exception as error:
    print("Admin creation failed:", error)

finally:
    if 'cursor' in locals():
        cursor.close()

    if 'connection' in locals():
        connection.close()
