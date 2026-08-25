"""Dependency Injection container and wiring."""
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.use_cases.auth.login import LoginUseCase
from app.use_cases.auth.logout import LogoutUseCase
from app.use_cases.auth.refresh_token import RefreshTokenUseCase
from app.use_cases.auth.register import RegisterUseCase
from app.use_cases.auth.reset_password import ResetPasswordUseCase
from app.use_cases.auth.verify_email import VerifyEmailUseCase
from app.use_cases.chat.get_history import GetHistoryUseCase
from app.use_cases.chat.send_message import SendMessageUseCase
from app.use_cases.user.get_profile import GetProfileUseCase
from app.use_cases.user.update_profile import UpdateProfileUseCase
from infrastructure.cache.cache_service_impl import CacheServiceImpl
from infrastructure.cache.redis_client import RedisClient
from infrastructure.database.connection import get_db
from infrastructure.email.smtp_service import SmtpEmailService
from infrastructure.database.repositories.message_repo_impl import MessageRepositoryImpl
from infrastructure.database.repositories.token_repo_impl import TokenRepositoryImpl
from infrastructure.database.repositories.user_repo_impl import UserRepositoryImpl
from infrastructure.security.jwt_handler import JwtService
from infrastructure.security.password_hasher import PasswordHasher
from core.config import settings

# Singletons
redis_client = RedisClient(settings.REDIS_URL)
cache_service = CacheServiceImpl(redis_client)

smtp_service = SmtpEmailService(
    host=settings.SMTP_HOST,
    port=settings.SMTP_PORT,
    username=settings.SMTP_USER,
    password=settings.SMTP_PASS.get_secret_value(),
)

jwt_service = JwtService(
    secret_key=settings.SECRET_KEY.get_secret_value(),
    algorithm=settings.ALGORITHM,
    access_expire_minutes=settings.ACCESS_TOKEN_EXPIRE,
    refresh_expire_days=settings.REFRESH_TOKEN_EXPIRE,
)

password_hasher = PasswordHasher()


# Repositories
def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepositoryImpl:
    return UserRepositoryImpl(db)


def get_token_repo(db: AsyncSession = Depends(get_db)) -> TokenRepositoryImpl:
    return TokenRepositoryImpl(db)


def get_message_repo(db: AsyncSession = Depends(get_db)) -> MessageRepositoryImpl:
    return MessageRepositoryImpl(db)


# Use cases
def get_register_uc(
    user_repo: UserRepositoryImpl = Depends(get_user_repo),
) -> RegisterUseCase:
    return RegisterUseCase(user_repo, smtp_service, password_hasher)


def get_login_uc(
    user_repo: UserRepositoryImpl = Depends(get_user_repo),
    token_repo: TokenRepositoryImpl = Depends(get_token_repo),
) -> LoginUseCase:
    return LoginUseCase(
        user_repo, token_repo, jwt_service, password_hasher, settings.REFRESH_TOKEN_EXPIRE
    )


def get_refresh_uc(
    token_repo: TokenRepositoryImpl = Depends(get_token_repo),
) -> RefreshTokenUseCase:
    return RefreshTokenUseCase(token_repo, jwt_service, password_hasher)


def get_logout_uc(
    token_repo: TokenRepositoryImpl = Depends(get_token_repo),
) -> LogoutUseCase:
    return LogoutUseCase(token_repo, password_hasher)


def get_verify_email_uc(
    user_repo: UserRepositoryImpl = Depends(get_user_repo),
) -> VerifyEmailUseCase:
    return VerifyEmailUseCase(user_repo, cache_service)


def get_reset_password_uc(
    user_repo: UserRepositoryImpl = Depends(get_user_repo),
) -> ResetPasswordUseCase:
    return ResetPasswordUseCase(user_repo, smtp_service, cache_service, password_hasher)


def get_send_message_uc(
    message_repo: MessageRepositoryImpl = Depends(get_message_repo),
) -> SendMessageUseCase:
    return SendMessageUseCase(message_repo)


def get_get_history_uc(
    message_repo: MessageRepositoryImpl = Depends(get_message_repo),
) -> GetHistoryUseCase:
    return GetHistoryUseCase(message_repo)


def get_get_profile_uc(
    user_repo: UserRepositoryImpl = Depends(get_user_repo),
) -> GetProfileUseCase:
    return GetProfileUseCase(user_repo)


def get_update_profile_uc(
    user_repo: UserRepositoryImpl = Depends(get_user_repo),
) -> UpdateProfileUseCase:
    return UpdateProfileUseCase(user_repo)
