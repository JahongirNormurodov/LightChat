"""RegisterUseCase — creates a new user account."""
from app.domain.entities.user import UserEntity
from app.interfaces.repositories.user_repo import IUserRepository
from app.interfaces.services.email_service import IEmailService
from app.domain.value_objects.exceptions import UserAlreadyExistsError


class RegisterUseCase:

    def __init__(
        self,
        user_repo: IUserRepository,
        email_service: IEmailService,
        password_hasher,
    ) -> None:
        self._users = user_repo
        self._email = email_service
        self._hasher = password_hasher

    async def execute(
        self,
        username: str,
        email: str,
        password: str,
    ) -> UserEntity:
        if await self._users.get_by_email(email):
            raise UserAlreadyExistsError(email)
        if await self._users.get_by_username(username):
            raise UserAlreadyExistsError(username)

        hashed = self._hasher.hash(password)
        user = await self._users.create(
            username=username,
            email=email,
            hashed_password=hashed,
        )

        # Send async verification email
        verify_token = self._hasher.generate_token()
        await self._email.send_verification_email(email, verify_token)

        return user
