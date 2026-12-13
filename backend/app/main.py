"""Application factory."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core import config
from app.database import create_session_factory
from app.errors import register_error_handlers
from app.routers import auth, bookings, events


def create_app(database_url: str = config.DATABASE_URL) -> FastAPI:
    app = FastAPI(title="Event Ticket Booking System")
    app.state.session_factory = create_session_factory(database_url)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.CORS_ORIGINS,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_error_handlers(app)
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app
