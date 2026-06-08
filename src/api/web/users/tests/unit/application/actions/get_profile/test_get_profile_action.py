import pytest

from src.api.web.users.adapters.repo import UsersForReadInMemoryRepo
from src.api.web.users.application.actions.get_profile.action import GetUserProfileAction
from src.api.web.users.application.actions.get_profile.query import GetUserProfileQuery
from src.api.web.users.application.repo_dto.user_profile import GetUserProfileRepoOutput
from src.api.web.users.common_enums import UserRoleEnum
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.users.domain.permissions import PermissionDomainEnum


class TestGetProfileAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = UsersForReadInMemoryRepo()
        self.action = GetUserProfileAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_read__proper_call__return_expected(self):
        # arrange
        user_id = 1
        expected_profile = GetUserProfileRepoOutput(
            email='test_user@logistics.ru',
            last_name=None,
            first_name=None,
            middle_name=None,
            full_name=None,
            phone=None,
            position=None,
            comment=None,
            role=UserRoleEnum.LOGIST_KC,
            permissions={PermissionDomainEnum.tariffication.tariffs_report.rw},
        )
        self.repo.objects[user_id] = expected_profile

        # act
        action_result = await self.action.read(
            query=GetUserProfileQuery(user_id=user_id),
        )

        # assert
        assert action_result.email == expected_profile.email
        assert action_result.role == expected_profile.role.value
        assert action_result.permissions == expected_profile.permissions
