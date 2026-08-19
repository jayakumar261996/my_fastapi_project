from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.assignment import ItemAssignment
from app.models.user import User
from app.repositories.assignment_repository import AssignmentRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.user_repository import UserRepository
from app.core.enums import AssignmentStatusEnum
from app.core.exceptions import (
    PermissionDeniedException,
    ResourceNotFoundException,
    ConflictException,
    InvalidStateTransitionException,
    ItemAlreadyAssignedException,
)
from app.core.security import ROLE_SUPERADMIN, ROLE_ADMIN


class AssignmentService:
    """Business logic for item assignment operations"""

    @staticmethod
    def get_assignment_by_id(db: Session, assignment_id: int) -> ItemAssignment:
        """Get assignment by ID or raise 404"""
        assignment = AssignmentRepository.get_by_id(db, assignment_id)
        if not assignment:
            raise ResourceNotFoundException("Assignment", assignment_id)
        return assignment

    @staticmethod
    def create_assignment(
        db: Session,
        current_user: User,
        item_id: int,
        assigned_to_user_id: int,
        notes: str | None = None,
    ) -> ItemAssignment:
        """
        Create new assignment.

        Permissions:
        - Only ADMIN/SUPERADMIN can create assignments
        - Item must exist and not have active assignment
        - User must exist and be active
        """
        if current_user.role not in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            raise PermissionDeniedException(
                "Only ADMIN and SUPERADMIN can create assignments"
            )

        # Verify item exists
        item = ItemRepository.get_by_id(db, item_id)
        if not item:
            raise ResourceNotFoundException("Item", item_id)

        # Check if item already has active assignment
        if AssignmentRepository.has_active_assignment(db, item_id):
            raise ItemAlreadyAssignedException(item_id)

        # Verify target user exists and is active
        user = UserRepository.get_by_id(db, assigned_to_user_id)
        if not user:
            raise ResourceNotFoundException("User", assigned_to_user_id)

        if not user.is_active:
            raise ConflictException("Cannot assign item to inactive user")

        # Create assignment
        assignment = ItemAssignment(
            item_id=item_id,
            assigned_to_user_id=assigned_to_user_id,
            assigned_by_user_id=current_user.id,
            status=AssignmentStatusEnum.ASSIGNED.value,
            notes=notes,
        )

        try:
            return AssignmentRepository.create(db, assignment)
        except IntegrityError:
            db.rollback()
            raise ItemAlreadyAssignedException(item_id) from None

    @staticmethod
    def get_assignment(
        db: Session,
        current_user: User,
        assignment_id: int,
    ) -> ItemAssignment:
        """
        Get assignment with resource-level authorization.

        Permissions:
        - USER: Can only view own assignments
        - ADMIN/SUPERADMIN: Can view all assignments
        """
        assignment = AssignmentService.get_assignment_by_id(db, assignment_id)

        if current_user.role not in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            # USER can only view own assignments
            if assignment.assigned_to_user_id != current_user.id:
                raise PermissionDeniedException(
                    "You can only view your own assignments"
                )

        return assignment

    @staticmethod
    def list_assignments(
        db: Session,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
        item_id: int | None = None,
        status: str | None = None,
        assigned_to_user_id: int | None = None,
    ) -> tuple[list[ItemAssignment], int]:
        """
        List assignments with resource-level authorization.

        Permissions:
        - USER: Can only list own assignments
        - ADMIN/SUPERADMIN: Can list all assignments
        """
        if current_user.role in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            # Can view all assignments
            assignments, total = AssignmentRepository.get_all(
                db,
                skip=skip,
                limit=limit,
                item_id=item_id,
                status=status,
                assigned_to_user_id=assigned_to_user_id,
            )
            return assignments, total

        # USER can only view own assignments
        if assigned_to_user_id and assigned_to_user_id != current_user.id:
            raise PermissionDeniedException(
                "You can only view your own assignments"
            )

        # Get own assignments
        assignments = AssignmentRepository.get_all_for_user(
            db,
            current_user.id,
            status=status,
        )

        # Filter by item if provided
        if item_id:
            assignments = [a for a in assignments if a.item_id == item_id]

        total = len(assignments)

        # Apply pagination
        assignments = assignments[skip: skip + limit]

        return assignments, total

    @staticmethod
    def update_assignment_status(
        db: Session,
        current_user: User,
        assignment_id: int,
        new_status: str,
        return_date: datetime | None = None,
        notes: str | None = None,
    ) -> ItemAssignment:
        """
        Update assignment status.

        Permissions:
        - Only ADMIN/SUPERADMIN can update assignments

        Valid transitions:
        - assigned → returned
        - assigned → damaged
        - assigned → lost
        - returned → assigned (reassign)
        - damaged → assigned (after repair)
        - lost → assigned (replacement)
        """
        if current_user.role not in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            raise PermissionDeniedException(
                "Only ADMIN and SUPERADMIN can update assignments"
            )

        assignment = AssignmentService.get_assignment_by_id(db, assignment_id)
        current_status = assignment.status

        # Validate state transition
        valid_transitions = {
            AssignmentStatusEnum.ASSIGNED.value: {
                AssignmentStatusEnum.RETURNED.value,
                AssignmentStatusEnum.DAMAGED.value,
                AssignmentStatusEnum.LOST.value,
            },
            AssignmentStatusEnum.RETURNED.value: {AssignmentStatusEnum.ASSIGNED.value},
            AssignmentStatusEnum.DAMAGED.value: {AssignmentStatusEnum.ASSIGNED.value},
            AssignmentStatusEnum.LOST.value: {AssignmentStatusEnum.ASSIGNED.value},
        }

        if new_status not in valid_transitions.get(current_status, set()):
            raise InvalidStateTransitionException(current_status, new_status)

        # Update status
        update_data = {
            "status": new_status,
            "return_date": return_date,
        }

        if notes:
            update_data["notes"] = notes

        return AssignmentRepository.update(db, assignment, **update_data)

    @staticmethod
    def return_item(
        db: Session,
        current_user: User,
        assignment_id: int,
        return_date: datetime | None = None,
        notes: str | None = None,
    ) -> ItemAssignment:
        """Return an item (status = returned)"""
        if not return_date:
            return_date = datetime.utcnow()

        return AssignmentService.update_assignment_status(
            db,
            current_user,
            assignment_id,
            AssignmentStatusEnum.RETURNED.value,
            return_date=return_date,
            notes=notes,
        )

    @staticmethod
    def report_damage(
        db: Session,
        current_user: User,
        assignment_id: int,
        description: str,
        severity: str = "medium",
    ) -> ItemAssignment:
        """Report item damage"""
        damage_notes = f"Damage Report ({severity}): {description}"

        return AssignmentService.update_assignment_status(
            db,
            current_user,
            assignment_id,
            AssignmentStatusEnum.DAMAGED.value,
            notes=damage_notes,
        )

    @staticmethod
    def report_loss(
        db: Session,
        current_user: User,
        assignment_id: int,
        description: str,
        incident_date: datetime | None = None,
    ) -> ItemAssignment:
        """Report item loss"""
        loss_notes = f"Loss Report: {description}"
        if incident_date:
            loss_notes += f" (Incident date: {incident_date})"

        return AssignmentService.update_assignment_status(
            db,
            current_user,
            assignment_id,
            AssignmentStatusEnum.LOST.value,
            notes=loss_notes,
        )

    @staticmethod
    def delete_assignment(
        db: Session,
        current_user: User,
        assignment_id: int,
    ) -> bool:
        """
        Delete assignment.

        Permissions:
        - Only SUPERADMIN can delete assignments
        """
        if current_user.role != ROLE_SUPERADMIN:
            raise PermissionDeniedException(
                "Only SUPERADMIN can delete assignments"
            )

        return AssignmentRepository.delete(db, assignment_id)
