"""Password hashing and JWT handling."""
from datetime import datetime, timedelta, timezone

import jwt
from passlib.context import CryptContext

from app.core import config

ALGORITHM = "HS256"
_passwords = CryptContext(
    schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=config.BCRYPT_ROUNDS
)


def hash_password(password: str) -> str:
    return _passwords.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return _passwords.verify(password, hashed_password)


def create_access_token(user_id: int) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=config.TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": str(user_id), "exp": expires_at}, config.SECRET_KEY, ALGORITHM)


def read_user_id(token: str) -> int | None:
    try:
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None
