from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from argon2 import PasswordHasher
from sqlalchemy import func, select

from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.users.adapters.db.models.users import Session
from src.users.adapters.repositories.users_alchemy_repo import PasswordHasherArgon2Repo, UsersAlchemyRepo
from src.users.application.repo.dto import LoginRepoInput, LoginRepoOutput
from src.users.domain.enums import SessionStatusEnum


class TestLoginAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = UsersAlchemyRepo(session_manager=AsyncAlchemySessionManager())
        self.password_hash_repo = PasswordHasherArgon2Repo(
            password_hasher=PasswordHasher(
                time_cost=settings.users.hasher_time_cost,
                memory_cost=settings.users.hasher_memory_cost,
                parallelism=settings.users.hasher_parallelism,
                hash_len=settings.users.hasher_hash_len,
                salt_len=settings.users.hasher_salt_len,
            ),
        )

    @pytest.mark.asyncio
    async def test_login__existing_user__returns_login_output_and_updates_profile(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        users_insert_user,
        users_fetch_admin_role_id,
        users_fetch_user_by_email,
    ) -> None:
        # arrange
        await self.repo.update_permissions()
        admin_role_id = await users_fetch_admin_role_id()
        email = 'login-user@example.com'
        user = await users_insert_user(
            email=email,
            role_id=admin_role_id,
        )
        user_data = self._build_login_input(email=user.email)
        expected_expires_at = datetime.fromtimestamp(user_data.expires_at, tz=UTC)

        # act
        async with assert_num_queries(2):
            result = await self.repo.login(user_data=user_data)

        # assert
        assert isinstance(result.session_token, UUID)
        assert result == LoginRepoOutput(
            user_id=user.id,
            email=user.email,
            session_token=result.session_token,
            expires_at=expected_expires_at,
        )

        db_session_in_active_transaction.expire_all()
        updated_user = await users_fetch_user_by_email(email)
        assert updated_user is not None
        assert updated_user.first_name == user_data.first_name
        assert updated_user.last_name == user_data.last_name
        assert updated_user.middle_name == user_data.patronymic
        assert updated_user.phone == user_data.phone
        assert updated_user.position == user_data.position
        assert str(updated_user.tn_id) == user_data.tn_id

    @pytest.mark.asyncio
    async def test_login__existing_user__creates_active_session(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        users_insert_user,
        users_fetch_admin_role_id,
    ) -> None:
        # arrange
        await self.repo.update_permissions()
        admin_role_id = await users_fetch_admin_role_id()
        user = await users_insert_user(
            email='login-user@example.com',
            role_id=admin_role_id,
        )
        user_id = user.id
        user_data = self._build_login_input(email=user.email)
        sessions_count_before = await db_session_in_active_transaction.scalar(
            select(func.count()).select_from(Session).where(Session.user_id == user.id),
        )

        # act
        async with assert_num_queries(2):
            result = await self.repo.login(user_data=user_data)

        # assert
        db_session_in_active_transaction.expire_all()
        session_row = await db_session_in_active_transaction.scalar(
            select(Session).where(Session.token == result.session_token),
        )
        sessions_count_after = await db_session_in_active_transaction.scalar(
            select(func.count()).select_from(Session).where(Session.user_id == user_id),
        )

        assert sessions_count_before == 0
        assert sessions_count_after == 1
        assert session_row is not None
        assert session_row.user_id == user_id
        assert session_row.status == SessionStatusEnum.ACTIVE
        assert session_row.expires_at == datetime.fromtimestamp(user_data.expires_at, tz=UTC)
        assert session_row.refresh_token == user_data.refresh_token

    @staticmethod
    def _build_login_input(*, email: str, expires_at: int | None = None) -> LoginRepoInput:
        return LoginRepoInput(
            email=email,
            first_name='Ivan',
            last_name='Ivanov',
            patronymic='Ivanovich',
            tn_id=str(uuid4()),
            phone='+79990000000',
            position='Logist',
            expires_at=expires_at or int((datetime.now(UTC) + timedelta(days=1)).timestamp()),
            refresh_token='digital-profile-refresh-token',
        )
