from uuid import uuid4

import pytest
from argon2 import PasswordHasher

from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.users.adapters.repositories.users_alchemy_repo import PasswordHasherArgon2Repo, UsersAlchemyRepo
from src.users.application.repo.dto import GetRefreshTokenRepoOutput
from src.users.domain.permissions import PermissionDomainEnum


class TestGetRefreshTokenAlchemyRepo:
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
    async def test_get_refresh_token__valid_session__returns_refresh_token_dto(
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
        refresh_token = uuid4().hex
        user_id = 1
        repo_user = await users_insert_user(
            email='session-user@example.com',
            role_id=admin_role_id,
        )
        user_id = repo_user.id
        await users_assign_user_permissions(
            user_id,
            [
                str(PermissionDomainEnum.admin.users.rw),
                str(PermissionDomainEnum.tariffication.delivery_rates.ro),
            ],
        )
        session_token = uuid4()
        repo_session = await users_insert_session(
            user_id=user_id,
            token=session_token,
            refresh_token=refresh_token,
        )
        session_id = repo_session.id
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(1):
            result = await self.repo.get_refresh_token(user_id=user_id)

        # assert
        assert result == GetRefreshTokenRepoOutput(
            session_id=session_id,
            refresh_token=refresh_token,
        )
