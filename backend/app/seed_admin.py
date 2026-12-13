"""Create the administrator account: `python -m app.seed_admin`.

Set ADMIN_EMAIL and ADMIN_PASSWORD to override the development defaults.
"""
import os

from sqlalchemy.orm import Session

from app.core import config
from app.core.security import hash_password
from app.database import create_session_factory
from app.schemas import Credentials
from app.services.auth_service import find_by_email, register_user

DEFAULT_EMAIL = "admin@example.com"
DEFAULT_PASSWORD = "Admin@12345"


def seed_admin(db: Session, email: str, password: str) -> None:
    """Create the admin, or take over the account if the email already exists.

    The password is always reset, so whoever registered the email first loses access.
    Raises ValueError for credentials the login endpoint would reject.
    """
    Credentials(email=email, password=password)
    user = find_by_email(db, email)
    if user is None:
        register_user(db, email, password, is_admin=True)
        return
    user.is_admin = True
    user.hashed_password = hash_password(password)
    db.commit()


def main() -> None:
    email = os.getenv("ADMIN_EMAIL", DEFAULT_EMAIL)
    password = os.getenv("ADMIN_PASSWORD", DEFAULT_PASSWORD)
    session_factory = create_session_factory(config.DATABASE_URL)
    with session_factory() as db:
        seed_admin(db, email, password)
    print(f"Admin ready: {email}")


if __name__ == "__main__":
    main()
