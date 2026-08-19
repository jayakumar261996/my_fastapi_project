from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.user import User
from app.core.enums import RoleEnum


class UserRepository:
    """Data access layer for User operations"""

    @staticmethod
    def create(db: Session, user: User) -> User:
        """Create a new user"""
        if not user.employee_id:
            user.employee_id = User.generate_next_employee_id(db)

        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_by_username(db: Session, username: str) -> User | None:
        """Get user by username"""
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_by_employee_id(db: Session, employee_id: str) -> User | None:
        """Get user by employee_id"""
        return db.query(User).filter(User.employee_id == employee_id).first()

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        role: str | None = None,
        department: str | None = None,
        is_active: bool | None = None,
    ) -> tuple[list[User], int]:
        """Get all users with optional filters, returns (users, total_count)"""
        query = db.query(User)

        if role:
            query = query.filter(User.role == role)

        if department:
            query = query.filter(User.department == department)

        if is_active is not None:
            query = query.filter(User.is_active == is_active)

        total = query.count()
        users = query.offset(skip).limit(limit).all()

        return users, total

    @staticmethod
    def update(db: Session, user: User, **kwargs) -> User:
        """Update user fields"""
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def delete(db: Session, user_id: int) -> bool:
        """Delete user (soft delete by deactivating)"""
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.is_active = False
            db.commit()
            return True
        return False

    @staticmethod
    def username_exists(db: Session, username: str) -> bool:
        """Check if username exists"""
        return db.query(User).filter(User.username == username).first() is not None

    @staticmethod
    def email_exists(db: Session, email: str) -> bool:
        """Check if email exists"""
        return db.query(User).filter(User.email == email).first() is not None

    @staticmethod
    def employee_id_exists(db: Session, employee_id: str) -> bool:
        """Check if employee_id exists"""
        return db.query(User).filter(User.employee_id == employee_id).first() is not None

    @staticmethod
    def get_count(db: Session) -> int:
        """Get total count of users"""
        return db.query(User).count()
