"""SmtpEmailService — sends emails via SMTP using asyncio and standard smtplib."""
import asyncio
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib

from loguru import logger

from app.interfaces.services.email_service import IEmailService
from core.config import settings


class SmtpEmailService(IEmailService):

    def __init__(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
        from_addr: str | None = None,
    ) -> None:
        self._host = host
        self._port = port
        self._username = username
        self._password = password
        self._from = from_addr or username or "no-reply@lightchat.local"

    def _send_sync(self, to: str, subject: str, html: str) -> None:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self._from
        msg["To"] = to
        msg.attach(MIMEText(html, "html"))

        try:
            with smtplib.SMTP(self._host, self._port, timeout=5) as server:
                if self._port == 587:
                    try:
                        server.starttls()
                    except smtplib.SMTPException:
                        pass
                if self._username and self._password:
                    server.login(self._username, self._password)
                server.send_message(msg)
        except Exception as e:
            logger.warning(f"SMTP send failed: {e}")

    async def _send(self, to: str, subject: str, html: str) -> None:
        await asyncio.to_thread(self._send_sync, to, subject, html)

    async def send_verification_email(self, to: str, token: str) -> None:
        link = f"{settings.APP_NAME} verification: {token}"
        await self._send(
            to=to,
            subject=f"Verify your {settings.APP_NAME} email",
            html=(
                f"<p>Click the link to verify your email:</p>"
                f"<p><a href='{link}'>{link}</a></p>"
            ),
        )

    async def send_password_reset_email(self, to: str, token: str) -> None:
        await self._send(
            to=to,
            subject=f"{settings.APP_NAME} — Password Reset",
            html=(
                f"<p>Your password reset token: <strong>{token}</strong></p>"
                f"<p>This token expires in 30 minutes.</p>"
            ),
        )

    async def send_plain(self, to: str, subject: str, body: str) -> None:
        await self._send(to=to, subject=subject, html=f"<pre>{body}</pre>")
