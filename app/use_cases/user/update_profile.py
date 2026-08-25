"""UpdateProfileUseCase — updates mutable fields on a user's profile."""
from typing import Optional
from app.domain.entities.user import ProfileEntity
from app.interfaces.repositories.user_repo import IUserRepository
from app.domain.value_objects.exceptions import UserNotFoundError


class UpdateProfileUseCase:

    def __init__(self, user_repo: IUserRepository) -> None:
        self._users = user_repo

    async def execute(
        self,
        user_id: int,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        bio: Optional[str] = None,
        website: Optional[str] = None,
        location: Optional[str] = None,
        avatar_url: Optional[str] = None,
        is_private: Optional[bool] = None,
    ) -> ProfileEntity:
        profile = await self._users.get_profile(user_id)
        if not profile:
            raise UserNotFoundError(str(user_id))

        if first_name is not None:   profile.first_name = first_name
        if last_name is not None:    profile.last_name  = last_name
        if bio is not None:          profile.bio        = bio
        if website is not None:      profile.website    = website
        if location is not None:     profile.location   = location
        if avatar_url is not None:   profile.avatar_url = avatar_url
        if is_private is not None:   profile.is_private = is_private

        return await self._users.update_profile(profile)
