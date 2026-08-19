import uuid
from types import SimpleNamespace

import pytest

from app.core.exceptions import PermissionDeniedException
from app.core.security import can_access_role, resolve_signup_role
from app.db.database import SessionLocal, Base, engine
from app.models.assignment import ItemAssignment
from app.models.user import User
from app.services.user_service import UserService


def test_first_user_is_superadmin():
    assert resolve_signup_role([]) == "superadmin"


def test_later_users_are_not_superadmin():
    assert resolve_signup_role(["superadmin"]) == "user"


def test_superadmin_can_access_admin_routes():
    user = SimpleNamespace(role="superadmin")
    assert can_access_role(user, "admin") is True


def test_admin_cannot_access_superadmin_only_routes():
    user = SimpleNamespace(role="admin")
    assert can_access_role(user, "superadmin") is False


def test_assignment_model_enforces_one_active_assignment_per_item():
    constraint_names = {
        constraint.name for constraint in ItemAssignment.__table__.constraints}
    assert "uq_active_assignment_per_item" in constraint_names


def test_employee_id_auto_generates_in_sequence():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        db.query(User).delete()
        db.commit()

        first_username = f"employee_id_user_1_{uuid.uuid4().hex[:8]}"
        second_username = f"employee_id_user_2_{uuid.uuid4().hex[:8]}"

        first_user = User(
            username=first_username,
            email=f"{first_username}@example.com",
            hashed_password="x",
            role="superadmin",
        )
        second_user = User(
            username=second_username,
            email=f"{second_username}@example.com",
            hashed_password="x",
            role="user",
        )

        db.add_all([first_user, second_user])
        db.commit()
        db.refresh(first_user)
        db.refresh(second_user)

        assert first_user.employee_id == "USER00001"
        assert second_user.employee_id == "USER00002"
    finally:
        db.close()


def test_admin_cannot_view_superadmin_profile():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        super_username = f"superadmin_profile_user_{uuid.uuid4().hex[:8]}"
        admin_username = f"admin_profile_user_{uuid.uuid4().hex[:8]}"

        superadmin = User(
            username=super_username,
            email=f"{super_username}@example.com",
            hashed_password="x",
            role="superadmin",
        )
        admin = User(
            username=admin_username,
            email=f"{admin_username}@example.com",
            hashed_password="x",
            role="admin",
        )
        db.add_all([superadmin, admin])
        db.commit()

        with pytest.raises(PermissionDeniedException):
            UserService.get_profile(db, admin, superadmin.id)
    finally:
        db.close()
