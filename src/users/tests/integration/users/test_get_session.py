from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from argon2 import PasswordHasher

from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.users.adapters.repositories.users_alchemy_repo import PasswordHasherArgon2Repo, UsersAlchemyRepo
from src.users.application.repo.dto import GetSessionRepoOutput
from src.users.domain.enums import SessionStatusEnum
from src.users.domain.permissions import PermissionDomainEnum
from src.users.domain.roles import RoleEnum


class TestGetSessionAlchemyRepo:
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
    async def test_get_session__active_session__returns_session_dto(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        users_insert_user,
        users_fetch_admin_role_id,
        users_insert_session,
        users_assign_user_permissions,
    ) -> None:
        # arrange
        await self.repo.update_permissions()
        admin_role_id = await users_fetch_admin_role_id()
        user = await users_insert_user(
            email='session-user@example.com',
            role_id=admin_role_id,
        )
        await users_assign_user_permissions(
            user.id,
            [
                str(PermissionDomainEnum.admin.users.rw),
                str(PermissionDomainEnum.tariffication.delivery_rates.ro),
            ],
        )
        session_token = uuid4()
        repo_session = await users_insert_session(
            user_id=user.id,
            token=session_token,
            refresh_token='stored-refresh-token',
        )
        session_id = repo_session.id
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(2):
            result = await self.repo.get_session(session_token=session_token)

        # assert
        assert result == GetSessionRepoOutput(
            session_id=session_id,
            user_id=user.id,
            user_role=RoleEnum.admin,
            email=user.email,
            permissions={
                str(PermissionDomainEnum.admin.users.rw),
                str(PermissionDomainEnum.tariffication.delivery_rates.ro),
            },
            full_name=user.full_name,
            tn_id=user.tn_id,
        )

    @pytest.mark.asyncio
    async def test_get_session__unknown_token__returns_none(self, assert_num_queries) -> None:
        # act
        async with assert_num_queries(1):
            result = await self.repo.get_session(session_token=uuid4())

        # assert
        assert result is None

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        'status',
        [SessionStatusEnum.EXPIRED, SessionStatusEnum.REVOKED, SessionStatusEnum.REPLACED],
    )
    async def test_get_session__invalid_session_status__returns_none(
        self,
        assert_num_queries,
        users_insert_user,
        users_fetch_admin_role_id,
        users_insert_session,
        status,
    ) -> None:
        # arrange
        await self.repo.update_permissions()
        admin_role_id = await users_fetch_admin_role_id()
        user = await users_insert_user(
            email='expired-session@example.com',
            role_id=admin_role_id,
        )
        session_token = uuid4()
        await users_insert_session(
            user_id=user.id,
            token=session_token,
            expires_at=datetime.now(UTC) + timedelta(minutes=1),
            status=status,
        )

        # act
        async with assert_num_queries(1):
            result = await self.repo.get_session(session_token=session_token)

        # assert
        assert result is None
