"""Abstract service port for email."""
from abc import ABC, abstractmethod


class IEmailService(ABC):

    @abstractmethod
    async def send_verification_email(self, to: str, token: str) -> None: ...

    @abstractmethod
    async def send_password_reset_email(self, to: str, token: str) -> None: ...

    @abstractmethod
    async def send_plain(self, to: str, subject: str, body: str) -> None: ...
