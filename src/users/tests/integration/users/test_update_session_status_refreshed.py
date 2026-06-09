from uuid import uuid4

import pytest
from argon2 import PasswordHasher

from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.users.adapters.repositories.users_alchemy_repo import PasswordHasherArgon2Repo, UsersAlchemyRepo
from src.users.domain.enums import SessionStatusEnum
from src.users.domain.permissions import PermissionDomainEnum


class TestUpdateSessionStatusRefreshedAlchemyRepo:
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
    async def test_update_session_status_refreshed__active_session__session_status_updated(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        users_insert_user,
        users_fetch_admin_role_id,
        users_insert_session,
        users_assign_user_permissions,
        users_fetch_session,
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
        session = await users_insert_session(
            user_id=user.id,
            token=session_token,
            refresh_token='stored-refresh-token',
        )
        session_id = session.id
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(1):
            await self.repo.update_session_status_refreshed(session_id=session_id)
        updated_session = await users_fetch_session(session_id=session_id)

        # assert
        assert updated_session.status == SessionStatusEnum.REPLACED
