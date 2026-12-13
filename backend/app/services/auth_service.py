"""Registration and authentication rules."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.errors import DomainError, Unauthorized
from app.models import User


def find_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email.lower()))


def register_user(db: Session, email: str, password: str, is_admin: bool = False) -> User:
    user = User(email=email.lower(), hashed_password=hash_password(password), is_admin=is_admin)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DomainError("This email is already registered")
    return user


def authenticate(db: Session, email: str, password: str) -> User:
    user = find_by_email(db, email)
    if user is None or not verify_password(password, user.hashed_password):
        raise Unauthorized("Incorrect email or password")
    return user
