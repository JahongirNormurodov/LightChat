"""Auth router endpoints."""
from fastapi import APIRouter, Depends, status

from api.v1.schemas.auth_schema import (
    AccessTokenResponse,
    ConfirmResetRequest,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    VerifyEmailRequest,
)
from api.v1.schemas.user_schema import UserOut
from app.use_cases.auth.login import LoginUseCase
from app.use_cases.auth.logout import LogoutUseCase
from app.use_cases.auth.refresh_token import RefreshTokenUseCase
from app.use_cases.auth.register import RegisterUseCase
from app.use_cases.auth.reset_password import ResetPasswordUseCase
from app.use_cases.auth.verify_email import VerifyEmailUseCase
from core.container import (
    get_login_uc,
    get_logout_uc,
    get_refresh_uc,
    get_register_uc,
    get_reset_password_uc,
    get_verify_email_uc,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(
    data: RegisterRequest,
    uc: RegisterUseCase = Depends(get_register_uc),
):
    return await uc.execute(data.username, data.email, data.password)


from fastapi.security import OAuth2PasswordRequestForm

@router.post("/login", response_model=TokenResponse)
async def login(
    data: OAuth2PasswordRequestForm = Depends(),
    uc: LoginUseCase = Depends(get_login_uc),
):
    # The OAuth2 spec uses 'username', but we treat it as 'email'
    return await uc.execute(data.username, data.password)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    data: LogoutRequest,
    uc: LogoutUseCase = Depends(get_logout_uc),
):
    await uc.execute(data.refresh_token)


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh_token(
    data: RefreshRequest,
    uc: RefreshTokenUseCase = Depends(get_refresh_uc),
):
    return await uc.execute(data.refresh_token)


@router.post("/verify-email", status_code=status.HTTP_204_NO_CONTENT)
async def verify_email(
    data: VerifyEmailRequest,
    uc: VerifyEmailUseCase = Depends(get_verify_email_uc),
):
    await uc.execute(data.token)


@router.post("/reset-password", status_code=status.HTTP_202_ACCEPTED)
async def request_password_reset(
    data: ResetPasswordRequest,
    uc: ResetPasswordUseCase = Depends(get_reset_password_uc),
):
    await uc.request_reset(data.email)
    return {"message": "If that email exists, a reset link was sent."}


@router.post("/reset-password/confirm", status_code=status.HTTP_204_NO_CONTENT)
async def confirm_password_reset(
    data: ConfirmResetRequest,
    uc: ResetPasswordUseCase = Depends(get_reset_password_uc),
):
    await uc.confirm_reset(data.token, data.new_password)
