"""Tests for LightChat API layer, schemas, endpoints, and error handlers using standard unittest."""
import unittest
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from main import app
from api.error_handlers import register_exception_handlers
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
from api.v1.schemas.user_schema import ProfileOut, UpdateProfileRequest, UserOut
from api.v1.schemas.message_schema import (
    ChatOut,
    CreateChatRequest,
    MessageOut,
    SendMessageRequest,
)
from app.domain.entities.user import UserEntity, ProfileEntity
from app.domain.entities.message import ChatEntity, MessageEntity
from app.domain.value_objects.exceptions import (
    ChatNotFoundError,
    InvalidCredentialsError,
    InvalidTokenError,
    MessageNotFoundError,
    PermissionDeniedError,
    UserAlreadyExistsError,
    UserNotFoundError,
)


class TestApiAndSchemas(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["app"], "LightChat")
        self.assertIn("status", data)

    def test_openapi_schema(self):
        response = self.client.get("/openapi.json")
        self.assertEqual(response.status_code, 200)
        schema = response.json()
        self.assertIn("paths", schema)
        self.assertIn("/api/v1/auth/register", schema["paths"])
        self.assertIn("/api/v1/auth/login", schema["paths"])
        self.assertIn("/api/v1/users/me", schema["paths"])
        self.assertIn("/api/v1/chats", schema["paths"])
        self.assertIn("/api/v1/chats/{chat_id}/messages", schema["paths"])

    def test_auth_schemas_validation(self):
        # Valid register
        reg = RegisterRequest(
            username="john_doe",
            email="john@example.com",
            password="securepassword123",
        )
        self.assertEqual(reg.username, "john_doe")
        self.assertEqual(reg.email, "john@example.com")

        # Invalid email
        with self.assertRaises(ValidationError):
            RegisterRequest(
                username="john_doe",
                email="not-an-email",
                password="securepassword123",
            )

        # Password too short (< 8 chars)
        with self.assertRaises(ValidationError):
            RegisterRequest(
                username="john_doe",
                email="john@example.com",
                password="short",
            )

        # Valid login
        login = LoginRequest(email="john@example.com", password="pwd")
        self.assertEqual(login.email, "john@example.com")

        # Token response
        token_resp = TokenResponse(access_token="acc", refresh_token="ref")
        self.assertEqual(token_resp.token_type, "bearer")

        access_resp = AccessTokenResponse(access_token="acc")
        self.assertEqual(access_resp.token_type, "bearer")

    def test_user_schemas_from_attributes(self):
        now = datetime.now(timezone.utc)
        user_ent = UserEntity(
            id=1,
            username="alice",
            email="alice@example.com",
            hashed_password="hash",
            is_active=True,
            is_verified=True,
            is_superuser=False,
            created_at=now,
            updated_at=now,
        )
        out = UserOut.model_validate(user_ent)
        self.assertEqual(out.id, 1)
        self.assertEqual(out.username, "alice")
        self.assertEqual(out.email, "alice@example.com")

        profile_ent = ProfileEntity(
            id=1,
            user_id=1,
            first_name="Alice",
            last_name="Smith",
            bio="Hello world",
            updated_at=now,
        )
        p_out = ProfileOut.model_validate(profile_ent)
        self.assertEqual(p_out.first_name, "Alice")
        self.assertEqual(p_out.full_name, "Alice Smith")

        req = UpdateProfileRequest(first_name="Alicia", bio="New bio")
        dumped = req.model_dump(exclude_unset=True)
        self.assertEqual(dumped, {"first_name": "Alicia", "bio": "New bio"})

    def test_message_schemas_from_attributes(self):
        now = datetime.now(timezone.utc)
        chat_ent = ChatEntity(id=10, chat_type="private", created_at=now)
        c_out = ChatOut.model_validate(chat_ent)
        self.assertEqual(c_out.id, 10)
        self.assertEqual(c_out.chat_type, "private")

        msg_ent = MessageEntity(
            id=100,
            chat_id=10,
            sender_id=1,
            content="Hello!",
            message_type="text",
            created_at=now,
            updated_at=now,
        )
        m_out = MessageOut.model_validate(msg_ent)
        self.assertEqual(m_out.id, 100)
        self.assertEqual(m_out.content, "Hello!")

        # Create chat validation
        chat_req = CreateChatRequest(chat_type="group", member_ids=[1, 2, 3])
        self.assertEqual(chat_req.chat_type, "group")
        self.assertEqual(len(chat_req.member_ids), 3)

        # Invalid chat type
        with self.assertRaises(ValidationError):
            CreateChatRequest(chat_type="broadcast", member_ids=[1])

    def test_exception_handlers_registered(self):
        test_app = FastAPI()
        register_exception_handlers(test_app)

        @test_app.get("/error/user-exists")
        async def throw_user_exists():
            raise UserAlreadyExistsError("test@test.com")

        @test_app.get("/error/not-found")
        async def throw_not_found():
            raise UserNotFoundError("42")

        @test_app.get("/error/invalid-creds")
        async def throw_invalid_creds():
            raise InvalidCredentialsError()

        @test_app.get("/error/forbidden")
        async def throw_forbidden():
            raise PermissionDeniedError("not allowed")

        test_client = TestClient(test_app)
        self.assertEqual(test_client.get("/error/user-exists").status_code, 409)
        self.assertEqual(test_client.get("/error/not-found").status_code, 404)
        self.assertEqual(test_client.get("/error/invalid-creds").status_code, 401)
        self.assertEqual(test_client.get("/error/forbidden").status_code, 403)


if __name__ == "__main__":
    unittest.main()
