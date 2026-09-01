from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import String, Text, Date, DateTime, ForeignKey, Numeric, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    name: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(Text)

    asset_tag: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )

    purchase_date: Mapped[date | None] = mapped_column(Date)

    purchase_cost: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))

    condition: Mapped[str] = mapped_column(
        String(20),
        default="good",
        nullable=False,
    )

    created_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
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

    # Relationships
    created_by_user: Mapped["User"] = relationship(
        "User",
        back_populates="items_created",
        foreign_keys=[created_by_user_id],
    )

    assignments: Mapped[list["ItemAssignment"]] = relationship(
        "ItemAssignment",
        back_populates="item",
        cascade="all, delete-orphan",
    )

    documents: Mapped[list["Document"]] = relationship(
        "Document",
        back_populates="related_item",
        cascade="all, delete-orphan",
    )

    # Indexes
    __table_args__ = (
        Index("idx_name", "name"),
        Index("idx_asset_tag", "asset_tag"),
        Index("idx_category", "category"),
        Index("idx_created_by", "created_by_user_id"),
    )
