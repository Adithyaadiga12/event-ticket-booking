"""Runtime settings, overridable through environment variables."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-change-me-in-production")
TOKEN_EXPIRE_MINUTES = int(os.getenv("TOKEN_EXPIRE_MINUTES", "720"))
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")
BCRYPT_ROUNDS = int(os.getenv("BCRYPT_ROUNDS", "12"))
