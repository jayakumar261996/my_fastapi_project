from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class ItemAssignment(Base):
    __tablename__ = "item_assignments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    item_id: Mapped[int] = mapped_column(
        ForeignKey("items.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    assigned_to_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    assigned_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    assignment_date: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    return_date: Mapped[datetime | None] = mapped_column(DateTime)

    status: Mapped[str] = mapped_column(
        String(20),
        default="assigned",
        nullable=False,
        index=True,
    )

    notes: Mapped[str | None] = mapped_column(Text)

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

    # Relationships
    item: Mapped["Item"] = relationship(
        "Item",
        back_populates="assignments",
        foreign_keys=[item_id],
    )

    assigned_to_user: Mapped["User"] = relationship(
        "User",
        back_populates="assignments_received",
        foreign_keys=[assigned_to_user_id],
    )

    assigned_by_user: Mapped["User"] = relationship(
        "User",
        back_populates="assignments_created",
        foreign_keys=[assigned_by_user_id],
    )

    documents: Mapped[list["Document"]] = relationship(
        "Document",
        back_populates="related_assignment",
        cascade="all, delete-orphan",
    )

    # Constraints and Indexes
    # A single item may have only one active assignment at a time.
    # Historical records are preserved by updating the status of the existing
    # assignment rather than deleting it, so the old record remains for audit.
    __table_args__ = (
        UniqueConstraint(
            "item_id",
            "status",
            name="uq_active_assignment_per_item",
        ),
        Index("idx_assigned_to", "assigned_to_user_id"),
        Index("idx_assigned_by", "assigned_by_user_id"),
        Index("idx_item", "item_id"),
        Index("idx_status", "status"),
        Index("idx_assignment_date", "assignment_date"),
    )
