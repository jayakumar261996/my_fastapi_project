from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.assignment import ItemAssignment


class AssignmentRepository:
    """Data access layer for ItemAssignment operations"""

    @staticmethod
    def create(db: Session, assignment: ItemAssignment) -> ItemAssignment:
        """Create a new assignment"""
        db.add(assignment)
        db.commit()
        db.refresh(assignment)
        return assignment

    @staticmethod
    def get_by_id(db: Session, assignment_id: int) -> ItemAssignment | None:
        """Get assignment by ID"""
        return db.query(ItemAssignment).filter(ItemAssignment.id == assignment_id).first()

    @staticmethod
    def get_active_for_item(db: Session, item_id: int) -> ItemAssignment | None:
        """Get active (assigned) assignment for an item"""
        return db.query(ItemAssignment).filter(
            and_(
                ItemAssignment.item_id == item_id,
                ItemAssignment.status == "assigned",
            )
        ).first()

    @staticmethod
    def get_all_for_item(db: Session, item_id: int) -> list[ItemAssignment]:
        """Get all assignments for an item"""
        return db.query(ItemAssignment).filter(ItemAssignment.item_id == item_id).all()

    @staticmethod
    def get_all_for_user(
        db: Session,
        user_id: int,
        status: str | None = None,
    ) -> list[ItemAssignment]:
        """Get all assignments for a user (received by user)"""
        query = db.query(ItemAssignment).filter(
            ItemAssignment.assigned_to_user_id == user_id)

        if status:
            query = query.filter(ItemAssignment.status == status)

        return query.all()

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        assigned_to_user_id: int | None = None,
        item_id: int | None = None,
        status: str | None = None,
    ) -> tuple[list[ItemAssignment], int]:
        """Get all assignments with optional filters, returns (assignments, total_count)"""
        query = db.query(ItemAssignment)

        if assigned_to_user_id:
            query = query.filter(
                ItemAssignment.assigned_to_user_id == assigned_to_user_id)

        if item_id:
            query = query.filter(ItemAssignment.item_id == item_id)

        if status:
            query = query.filter(ItemAssignment.status == status)

        total = query.count()
        assignments = query.offset(skip).limit(limit).all()

        return assignments, total

    @staticmethod
    def update(db: Session, assignment: ItemAssignment, **kwargs) -> ItemAssignment:
        """Update assignment fields"""
        for key, value in kwargs.items():
            if hasattr(assignment, key) and key not in ["id", "item_id", "assigned_to_user_id", "assigned_by_user_id", "created_at"]:
                setattr(assignment, key, value)
        db.commit()
        db.refresh(assignment)
        return assignment

    @staticmethod
    def delete(db: Session, assignment_id: int) -> bool:
        """Delete assignment"""
        assignment = db.query(ItemAssignment).filter(
            ItemAssignment.id == assignment_id).first()
        if assignment:
            db.delete(assignment)
            db.commit()
            return True
        return False

    @staticmethod
    def get_count(db: Session, status: str | None = None) -> int:
        """Get total count of assignments"""
        query = db.query(ItemAssignment)
        if status:
            query = query.filter(ItemAssignment.status == status)
        return query.count()

    @staticmethod
    def has_active_assignment(db: Session, item_id: int) -> bool:
        """Check if item has active assignment"""
        return db.query(ItemAssignment).filter(
            and_(
                ItemAssignment.item_id == item_id,
                ItemAssignment.status == "assigned",
            )
        ).first() is not None
