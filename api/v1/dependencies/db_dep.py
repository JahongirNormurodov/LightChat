"""Database dependency for FastAPI."""
from infrastructure.database.connection import get_db

__all__ = ["get_db"]
