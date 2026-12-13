"""Application factory."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core import config
from app.database import create_session_factory


def create_app(database_url: str = config.DATABASE_URL) -> FastAPI:
    app = FastAPI(title="Event Ticket Booking System")
    app.state.session_factory = create_session_factory(database_url)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.CORS_ORIGINS,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app
