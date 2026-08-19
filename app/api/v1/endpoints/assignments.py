from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import (
    get_current_user,
    require_admin_or_superadmin,
    require_superadmin,
)
from app.db.database import get_db
from app.models.user import User
from app.services.assignment_service import AssignmentService
from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentUpdate,
    AssignmentReturnRequest,
    AssignmentDamageReport,
    AssignmentLossReport,
    AssignmentResponse,
    AssignmentListResponse,
)


router = APIRouter(
    prefix="/assignments",
    tags=["Assignments"],
)


@router.post(
    "",
    response_model=AssignmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_assignment(
    assignment_data: AssignmentCreate,
    current_user: User = Depends(require_admin_or_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Create new item assignment.

    **Permissions:** ADMIN, SUPERADMIN
    - Item must exist and not have active assignment
    - Target user must exist and be active
    """
    assignment = AssignmentService.create_assignment(
        db,
        current_user,
        item_id=assignment_data.item_id,
        assigned_to_user_id=assignment_data.assigned_to_user_id,
        notes=assignment_data.notes,
    )
    return assignment


@router.get(
    "",
    response_model=AssignmentListResponse,
)
def list_assignments(
    skip: int = 0,
    limit: int = 100,
    item_id: int | None = None,
    status: str | None = None,
    assigned_to_user_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List assignments.

    Permissions:
    - ADMIN/SUPERADMIN: Can list all assignments
    - USER: Can only list their own assignments

    Query parameters:
    - item_id: Filter by item
    - status: Filter by status (assigned, returned, damaged, lost)
    - assigned_to_user_id: Filter by recipient user
    """
    assignments, total = AssignmentService.list_assignments(
        db,
        current_user,
        skip=skip,
        limit=limit,
        item_id=item_id,
        status=status,
        assigned_to_user_id=assigned_to_user_id,
    )

    total_pages = (total + limit - 1) // limit

    return {
        "total": total,
        "page": skip // limit + 1,
        "limit": limit,
        "total_pages": total_pages,
        "items": assignments,
    }


@router.get(
    "/{assignment_id}",
    response_model=AssignmentResponse,
)
def get_assignment(
    assignment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get assignment details.

    Permissions:
    - ADMIN/SUPERADMIN: Can view any assignment
    - USER: Can only view their own assignments
    """
    assignment = AssignmentService.get_assignment(
        db, current_user, assignment_id)
    return assignment


@router.put(
    "/{assignment_id}",
    response_model=AssignmentResponse,
)
def update_assignment(
    assignment_id: int,
    assignment_data: AssignmentUpdate,
    current_user: User = Depends(require_admin_or_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Update assignment.

    **Permissions:** ADMIN, SUPERADMIN

    Valid status transitions:
    - assigned → returned, damaged, lost
    - returned → assigned
    - damaged → assigned
    - lost → assigned
    """
    assignment = AssignmentService.update_assignment_status(
        db,
        current_user,
        assignment_id,
        new_status=assignment_data.status,
        return_date=assignment_data.return_date,
        notes=assignment_data.notes,
    )
    return assignment


@router.post(
    "/{assignment_id}/actions/return",
    response_model=AssignmentResponse,
)
def return_item(
    assignment_id: int,
    return_data: AssignmentReturnRequest,
    current_user: User = Depends(require_admin_or_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Return an assigned item (action endpoint).

    **Permissions:** ADMIN, SUPERADMIN
    """
    assignment = AssignmentService.return_item(
        db,
        current_user,
        assignment_id,
        return_date=return_data.return_date,
        notes=return_data.notes,
    )
    return assignment


@router.post(
    "/{assignment_id}/actions/damage",
    response_model=AssignmentResponse,
)
def report_damage(
    assignment_id: int,
    damage_data: AssignmentDamageReport,
    current_user: User = Depends(require_admin_or_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Report item damage (action endpoint).

    **Permissions:** ADMIN, SUPERADMIN
    """
    assignment = AssignmentService.report_damage(
        db,
        current_user,
        assignment_id,
        description=damage_data.description,
        severity=damage_data.severity,
    )
    return assignment


@router.post(
    "/{assignment_id}/actions/loss",
    response_model=AssignmentResponse,
)
def report_loss(
    assignment_id: int,
    loss_data: AssignmentLossReport,
    current_user: User = Depends(require_admin_or_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Report item loss (action endpoint).

    **Permissions:** ADMIN, SUPERADMIN
    """
    assignment = AssignmentService.report_loss(
        db,
        current_user,
        assignment_id,
        description=loss_data.description,
        incident_date=loss_data.incident_date,
    )
    return assignment


@router.delete(
    "/{assignment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_assignment(
    assignment_id: int,
    current_user: User = Depends(require_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Delete assignment.

    **Permissions:** SUPERADMIN only
    """
    AssignmentService.delete_assignment(db, current_user, assignment_id)
    return None
