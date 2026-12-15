
import os
import pg8000
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    connection = pg8000.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 5432)),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        ssl_context=True
    )

    return connection


# Test database connection
try:
    connection = get_db_connection()
    print("Supabase PostgreSQL Connected Successfully!")
    connection.close()

except Exception as error:
    print("Database Connection Failed:", error)
