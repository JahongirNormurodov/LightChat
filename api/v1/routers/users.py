"""Users router endpoints."""
from fastapi import APIRouter, Depends

from api.v1.dependencies.auth_dep import get_current_user
from api.v1.schemas.user_schema import ProfileOut, UpdateProfileRequest, UserOut
from app.domain.entities.user import UserEntity
from app.use_cases.user.get_profile import GetProfileUseCase
from app.use_cases.user.update_profile import UpdateProfileUseCase
from core.container import get_get_profile_uc, get_update_profile_uc

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
async def get_me(user: UserEntity = Depends(get_current_user)):
    return user


@router.get("/me/profile", response_model=ProfileOut)
async def get_my_profile(
    user: UserEntity = Depends(get_current_user),
    uc: GetProfileUseCase = Depends(get_get_profile_uc),
):
    return await uc.execute(user.id)


@router.patch("/me/profile", response_model=ProfileOut)
async def update_my_profile(
    data: UpdateProfileRequest,
    user: UserEntity = Depends(get_current_user),
    uc: UpdateProfileUseCase = Depends(get_update_profile_uc),
):
    return await uc.execute(
        user_id=user.id,
        **data.model_dump(exclude_unset=True),
    )
