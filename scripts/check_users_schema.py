"""Inspect the structure of the users table in the SQLite database."""

import sqlite3


def inspect_users_schema(database_path: str = "app.db") -> None:
    """Print each column name and type for the users table."""
    conn = sqlite3.connect(database_path)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()

    print("Users table columns:")
    for column in columns:
        print(f"  - {column[1]} ({column[2]})")

    conn.close()


if __name__ == "__main__":
    inspect_users_schema()
