from datetime import datetime

from sqlalchemy import String, Boolean, Text, DateTime, Index, event, select
from sqlalchemy.orm import Mapped, mapped_column, relationship, Session

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        default="user",
        nullable=False,
        index=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # Profile fields (nullable on creation)
    first_name: Mapped[str | None] = mapped_column(String(100))
    last_name: Mapped[str | None] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(20))
    address: Mapped[str | None] = mapped_column(Text)
    department: Mapped[str | None] = mapped_column(String(100))
    designation: Mapped[str | None] = mapped_column(String(100))
    employee_id: Mapped[str | None] = mapped_column(
        String(50), unique=True, index=True)

    # Profile image for user
    profile_image_url: Mapped[str | None] = mapped_column(Text)

    @staticmethod
    def generate_employee_id(connection) -> str:
        latest = connection.scalar(
            select(User.employee_id)
            .where(User.employee_id.isnot(None))
            .order_by(User.employee_id.desc())
            .limit(1)
        )

        if not latest:
            return "USER00001"

        numeric_part = latest.replace("USER", "")
        next_number = int(numeric_part) + 1
        return f"USER{next_number:05d}"

    # Relationships
    items_created: Mapped[list["Item"]] = relationship(
        "Item",
        back_populates="created_by_user",
        foreign_keys="Item.created_by_user_id",
    )
    assignments_received: Mapped[list["ItemAssignment"]] = relationship(
        "ItemAssignment",
        back_populates="assigned_to_user",
        foreign_keys="ItemAssignment.assigned_to_user_id",
    )
    assignments_created: Mapped[list["ItemAssignment"]] = relationship(
        "ItemAssignment",
        back_populates="assigned_by_user",
        foreign_keys="ItemAssignment.assigned_by_user_id",
    )
    documents: Mapped[list["Document"]] = relationship(
        "Document",
        back_populates="owner",
        foreign_keys="Document.owner_id",
    )
    refresh_sessions: Mapped[list["RefreshTokenSession"]] = relationship(
        "RefreshTokenSession",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # Indexes
    __table_args__ = (
        Index("idx_username", "username"),
        Index("idx_email", "email"),
        Index("idx_role", "role"),
        Index("idx_employee_id", "employee_id"),
    )

    @staticmethod
    def generate_next_employee_id(session: Session) -> str:
        used_numbers = set()

        for obj in list(session.new):
            if isinstance(obj, User) and obj.employee_id:
                try:
                    used_numbers.add(int(obj.employee_id.replace("USER", "")))
                except (TypeError, ValueError):
                    pass

        existing_rows = session.query(User.employee_id).filter(
            User.employee_id.isnot(None)
        ).all()

        for (employee_id,) in existing_rows:
            try:
                used_numbers.add(int(employee_id.replace("USER", "")))
            except (TypeError, ValueError):
                pass

        next_number = max(used_numbers, default=0) + 1
        return f"USER{next_number:05d}"


@event.listens_for(Session, "before_flush")
def assign_employee_ids(session, flush_context, instances):
    for obj in list(session.new):
        if isinstance(obj, User) and not obj.employee_id:
            obj.employee_id = User.generate_next_employee_id(session)
