from datetime import datetime
from typing import Iterable

from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshTokenSession


class RefreshTokenRepository:
    @staticmethod
    def create(db: Session, *, user_id: int, jti: str, family_id: str, token_hash: str, expires_at: datetime) -> RefreshTokenSession:
        session = RefreshTokenSession(
            user_id=user_id,
            jti=jti,
            family_id=family_id,
            token_hash=token_hash,
            expires_at=expires_at,
            issued_at=datetime.utcnow(),
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def get_by_jti(db: Session, jti: str) -> RefreshTokenSession | None:
        return db.query(RefreshTokenSession).filter(RefreshTokenSession.jti == jti).first()

    @staticmethod
    def get_by_hash(db: Session, token_hash: str) -> RefreshTokenSession | None:
        return db.query(RefreshTokenSession).filter(RefreshTokenSession.token_hash == token_hash).first()

    @staticmethod
    def revoke(db: Session, session: RefreshTokenSession, reason: str = "revoked") -> RefreshTokenSession:
        session.revoked_at = datetime.utcnow()
        session.revoked_reason = reason
        session.is_active = False
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def revoke_all_for_user(db: Session, user_id: int, reason: str = "user_revoked") -> int:
        sessions = db.query(RefreshTokenSession).filter(
            RefreshTokenSession.user_id == user_id,
            RefreshTokenSession.is_active.is_(True),
        ).all()

        for session in sessions:
            session.revoked_at = datetime.utcnow()
            session.revoked_reason = reason
            session.is_active = False

        db.commit()
        return len(sessions)

    @staticmethod
    def revoke_family(db: Session, family_id: str, reason: str = "token_reuse_detected") -> int:
        sessions = db.query(RefreshTokenSession).filter(
            RefreshTokenSession.family_id == family_id,
            RefreshTokenSession.is_active.is_(True),
        ).all()

        for session in sessions:
            session.revoked_at = datetime.utcnow()
            session.revoked_reason = reason
            session.is_active = False

        db.commit()
        return len(sessions)

    @staticmethod
    def get_active_sessions_for_user(db: Session, user_id: int) -> list[RefreshTokenSession]:
        return db.query(RefreshTokenSession).filter(
            RefreshTokenSession.user_id == user_id,
            RefreshTokenSession.is_active.is_(True),
        ).all()
