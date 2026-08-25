"""
Domain Exceptions — pure Python, no framework dependency.
"""


class DomainError(Exception):
    """Base for all domain-level errors."""


class UserNotFoundError(DomainError):
    def __init__(self, identifier: str = ""):
        super().__init__(f"User not found: {identifier}")


class UserAlreadyExistsError(DomainError):
    def __init__(self, email: str = ""):
        super().__init__(f"User already exists: {email}")


class InvalidCredentialsError(DomainError):
    def __init__(self):
        super().__init__("Invalid email or password.")


class InvalidTokenError(DomainError):
    def __init__(self, reason: str = ""):
        super().__init__(f"Invalid or expired token. {reason}".strip())


class TokenExpiredError(InvalidTokenError):
    def __init__(self):
        super(InvalidTokenError, self).__init__("Token has expired.")


class EmailNotVerifiedError(DomainError):
    def __init__(self):
        super().__init__("Email address is not verified.")


class PermissionDeniedError(DomainError):
    def __init__(self, action: str = ""):
        super().__init__(f"Permission denied: {action}".strip())


class ChatNotFoundError(DomainError):
    def __init__(self, chat_id: int = 0):
        super().__init__(f"Chat not found: {chat_id}")


class MessageNotFoundError(DomainError):
    def __init__(self, message_id: int = 0):
        super().__init__(f"Message not found: {message_id}")
