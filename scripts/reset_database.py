"""Reset the local SQLite database and print the current schema for inspection."""

import sqlite3
import sys

from app.db.database import Base, engine

sys.path.insert(0, ".")


def reset_database() -> None:
    """Drop all tables, recreate the schema, and print the column definitions."""
    print("Dropping all tables...")
    Base.metadata.drop_all(bind=engine)
    print("✓ All tables dropped")

    print("Creating new tables with updated schema...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created with new schema")

    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()

    for table_name in ["users", "items", "item_assignments"]:
        print(f"\n{table_name.upper()} table columns:")
        cursor.execute(f"PRAGMA table_info({table_name})")
        for column in cursor.fetchall():
            print(f"  - {column[1]} ({column[2]})")

    conn.close()
    print("\n✓ Database schema verification complete!")


if __name__ == "__main__":
    reset_database()
