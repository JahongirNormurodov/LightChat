"""Main FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.v1.routers import auth, chats, messages, users
from api.error_handlers import register_exception_handlers
from api.middleware import LoggingMiddleware
from core.config import settings
from core.events import lifespan
from core.logging import setup_logging

# Setup structured JSON logging
setup_logging(level="DEBUG" if settings.DEBUG else "INFO", fmt="json")

# Initialize app with lifespan
app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
    debug=settings.DEBUG,
)

# Middlewares
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware)

# Exception Handlers
register_exception_handlers(app)

# Routers
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(users.router, prefix="/api/v1", tags=["users"])
app.include_router(chats.router, prefix="/api/v1", tags=["chats"])
app.include_router(messages.router, prefix="/api/v1", tags=["messages"])


@app.get("/health", tags=["system"])
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
