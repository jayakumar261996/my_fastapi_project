import pytest

from app.core.exceptions import UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    validate_access_token,
    validate_refresh_token,
    rotate_refresh_token,
    revoke_refresh_token,
)
from app.db.database import SessionLocal, Base, engine
from app.models.refresh_token import RefreshTokenSession
from app.models.user import User


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        db.query(RefreshTokenSession).delete()
        db.query(User).delete()
        db.commit()
        yield db
    finally:
        db.close()


def test_access_and_refresh_tokens_are_distinct(db_session):
    user = User(
        username="token_user_1",
        email="token_user_1@example.com",
        hashed_password="x",
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    access_token = create_access_token(user)
    refresh_token = create_refresh_token(db_session, user)

    assert validate_access_token(access_token, db_session).id == user.id
    with pytest.raises(UnauthorizedException):
        validate_access_token(refresh_token, db_session)

    assert validate_refresh_token(refresh_token, db_session).id == user.id
    with pytest.raises(UnauthorizedException):
        validate_refresh_token(access_token, db_session)


def test_refresh_rotation_replaces_previous_token(db_session):
    user = User(
        username="token_user_2",
        email="token_user_2@example.com",
        hashed_password="x",
        role="admin",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    old_refresh = create_refresh_token(db_session, user)
    new_access, new_refresh = rotate_refresh_token(db_session, old_refresh)

    assert new_refresh != old_refresh
    assert new_access
    with pytest.raises(UnauthorizedException):
        validate_refresh_token(old_refresh, db_session)

    assert validate_refresh_token(new_refresh, db_session).id == user.id


def test_logout_revokes_refresh_session(db_session):
    user = User(
        username="token_user_3",
        email="token_user_3@example.com",
        hashed_password="x",
        role="superadmin",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    refresh_token = create_refresh_token(db_session, user)
    revoke_refresh_token(db_session, refresh_token)

    with pytest.raises(UnauthorizedException):
        validate_refresh_token(refresh_token, db_session)
