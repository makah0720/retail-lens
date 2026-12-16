
from pathlib import Path
import os
import json

import pg8000.dbapi
from dotenv import load_dotenv

# ======================================================
# 1. PROJECT CONFIGURATION
# ======================================================

BASE_DIR = Path(__file__).resolve().parents[1]

ENV_FILE = BASE_DIR / ".env"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# ======================================================
# 2. LOAD DATABASE CREDENTIALS
# ======================================================

if not ENV_FILE.exists():
    raise FileNotFoundError(".env file not found")

load_dotenv(ENV_FILE, override=True)

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": int(os.getenv("POSTGRES_PORT", "5433")),
    "database": os.getenv("POSTGRES_DB"),
    "user": os.getenv("POSTGRES_USER"),
    "password": os.getenv("POSTGRES_PASSWORD"),
    "timeout": 10
}

for field in ["database", "user", "password"]:
    if not DB_CONFIG[field]:
        raise ValueError(
            f"Missing configuration: {field}"
        )

# ======================================================
# 3. REUSABLE CONNECTION FUNCTION
# ======================================================

def get_connection():

    return pg8000.dbapi.connect(**DB_CONFIG)


# ======================================================
# 4. TEST DATABASE CONNECTION
# ======================================================

def test_connection():

    print("=" * 65)
    print("RETAILLENS - DATABASE CONNECTION TEST")
    print("=" * 65)

    print("\nHost:", DB_CONFIG["host"])
    print("Port:", DB_CONFIG["port"])
    print("Database:", DB_CONFIG["database"])
    print("Username:", DB_CONFIG["user"])
    print("Driver: pg8000")

    connection = None
    cursor = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]

        cursor.execute("SELECT current_database();")
        database = cursor.fetchone()[0]

        cursor.execute("SELECT current_user;")
        username = cursor.fetchone()[0]

        cursor.execute("SELECT 1;")
        test_result = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE';
        """)

        table_count = cursor.fetchone()[0]

        summary = {
            "connection_successful": True,
            "driver": "pg8000",
            "host": DB_CONFIG["host"],
            "port": DB_CONFIG["port"],
            "database": database,
            "username": username,
            "postgresql_version": version,
            "query_test_passed": test_result == 1,
            "public_schema_tables": table_count
        }

        output_file = (
            REPORT_DIR /
            "database_connection_summary.json"
        )

        with open(
            output_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(summary, file, indent=4)

        print("\nDATABASE CONNECTION SUCCESSFUL")

        print("\nPostgreSQL version:", version)
        print("Connected database:", database)
        print("Connected user:", username)
        print("SQL query test:", test_result == 1)
        print("Existing public tables:", table_count)

        print("\nReport saved to:", output_file)

        print("\n" + "=" * 65)
        print("DATABASE CONNECTION TEST PASSED")
        print("=" * 65)

    except Exception as error:

        print("\nDATABASE CONNECTION FAILED")
        print("Error:", error)

        raise SystemExit(1)

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ======================================================
# 5. PROGRAMME ENTRY POINT
# ======================================================

if __name__ == "__main__":

    test_connection()
