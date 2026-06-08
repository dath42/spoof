from __future__ import annotations

import pytest

from src.api.web.users.adapters.repositories.user_profile import UserProfileForReadAlchemyRepo
from src.api.web.users.application.repo_dto.user_profile import GetUserProfileRepoOutput
from src.api.web.users.common_enums import UserRoleEnum
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.users.adapters.repositories.users_alchemy_repo import UsersAlchemyRepo
from src.users.domain.permissions import PermissionDomainEnum
from src.users.domain.roles import RoleEnum


class TestUserProfileForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = UserProfileForReadAlchemyRepo(session_manager=AsyncAlchemySessionManager())
        self.write_repo = UsersAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.parametrize(
        'role_name',
        (
            RoleEnum.logist_kc.value,
            RoleEnum.logist_oks.value,
            RoleEnum.manager_oks.value,
            RoleEnum.admin.value,
            RoleEnum.doc_specialist.value,
        ),
    )
    @pytest.mark.asyncio
    async def test_get_user_profile__proper_call__proper_dto_returned(
        self,
        assert_num_queries,
        db_session_in_active_transaction,
        users_assign_user_permissions,
        users_fetch_role_id,
        users_insert_user,
        role_name,
    ):
        # arrange
        await self.write_repo.update_permissions()
        permissions = [
            PermissionDomainEnum.tariffication.tariffs_report.rw,
            PermissionDomainEnum.tariffication.delivery_rates.ro,
        ]
        role_id = await users_fetch_role_id(role_name=role_name)
        repo_user = await users_insert_user(email='test_user@logistics.ru', role_id=role_id)
        user_id = repo_user.id
        await users_assign_user_permissions(user_id=user_id, permission_codes=permissions)
        db_session_in_active_transaction.expire_all()

        # act
        async with assert_num_queries(2):
            result_dto: GetUserProfileRepoOutput | None = await self.repo.get_user_profile(user_id=user_id)

        # assert
        assert result_dto is not None
        assert result_dto.email == 'test_user@logistics.ru'
        assert result_dto.role == UserRoleEnum[role_name.upper()]
        assert result_dto.permissions == set(permissions)
