"""Create database tables and confirm a user can be inserted successfully."""

import sys
import traceback

from app.core.security import hash_password
from app.db.database import Base, SessionLocal, engine
from app.models.user import User

sys.path.insert(0, ".")


def bootstrap_database() -> None:
    """Create all tables and insert a sample superadmin user for quick verification."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created")

    db = SessionLocal()
    try:
        print("Testing user creation...")
        user_data = {
            "username": "testadmin",
            "email": "admin@test.com",
            "hashed_password": hash_password("TestPass123!"),
            "role": "superadmin",
        }

        user = User(**user_data)
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✓ User created successfully: {user.id}")
    except Exception as exc:
        print(f"✗ Error: {exc}")
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    bootstrap_database()
