"""Global exception handlers."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.value_objects.exceptions import (
    DomainError,
    InvalidCredentialsError,
    InvalidTokenError,
    PermissionDeniedError,
    UserAlreadyExistsError,
    UserNotFoundError,
    ChatNotFoundError,
    MessageNotFoundError,
)


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(UserAlreadyExistsError)
    async def user_exists_handler(request: Request, exc: UserAlreadyExistsError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(UserNotFoundError)
    @app.exception_handler(ChatNotFoundError)
    @app.exception_handler(MessageNotFoundError)
    async def not_found_handler(request: Request, exc: DomainError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(InvalidCredentialsError)
    @app.exception_handler(InvalidTokenError)
    async def auth_error_handler(request: Request, exc: DomainError):
        return JSONResponse(
            status_code=401,
            content={"detail": str(exc)},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(PermissionDeniedError)
    async def forbidden_handler(request: Request, exc: DomainError):
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    @app.exception_handler(DomainError)
    async def domain_error_handler(request: Request, exc: DomainError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})
