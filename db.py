
import os
import pg8000
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    host = os.getenv("DB_HOST")
    port = int(os.getenv("DB_PORT", 5432))
    database = os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")

    # Safe diagnostic information (never print password)
    print("Database configuration check:")
    print("Host:", repr(host))
    print("Port:", port)
    print("Database:", repr(database))
    print("User:", repr(user))
    print("Password configured:", bool(password))

    if not all([host, database, user, password]):
        raise ValueError("One or more database environment variables are missing.")

    connection = pg8000.connect(
        host=host,
        port=port,
        database=database,
        user=user,
        password=password,
        ssl_context=True
    )

    return connection


try:
    connection = get_db_connection()
    print("Supabase PostgreSQL Connected Successfully!")
    connection.close()

except Exception as error:
    print("Database Connection Failed:", error)
