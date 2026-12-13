"""Domain errors raised by services, and their translation into HTTP responses."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class DomainError(Exception):
    status_code = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class Unauthorized(DomainError):
    status_code = 401


class Forbidden(DomainError):
    status_code = 403


class NotFound(DomainError):
    status_code = 404


class Conflict(DomainError):
    status_code = 409


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    def handle_domain_error(_: Request, error: DomainError):
        return JSONResponse({"detail": error.message}, status_code=error.status_code)

    @app.exception_handler(RequestValidationError)
    def handle_validation_error(_: Request, error: RequestValidationError):
        detail = "; ".join(_describe(item) for item in error.errors())
        return JSONResponse({"detail": detail}, status_code=400)


def _describe(item: dict) -> str:
    field = ".".join(str(part) for part in item["loc"][1:])
    message = item["msg"].removeprefix("Value error, ")
    return f"{field}: {message}" if field else message
