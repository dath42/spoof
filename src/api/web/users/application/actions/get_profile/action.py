from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.users.application.actions.get_profile.result import GetUserProfileResult
from src.api.web.users.application.repositories.user_profile import UserProfileForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.users.application.actions.get_profile.query import GetUserProfileQuery
    from src.api.web.users.application.repo_dto.user_profile import GetUserProfileRepoOutput


class GetUserProfileAction(AbstractQueryAction[UserProfileForReadAbstractRepo, None]):
    """Экшен для получения профиля пользователя"""

    async def execute_query(self, query: GetUserProfileQuery) -> GetUserProfileResult:
        async with self.uow.use_session():
            try:
                user_profile_repo_dto: GetUserProfileRepoOutput = await self.repo.get_user_profile(
                    user_id=query.user_id,
                )
            except Exception as exc:
                self.logger.error(f'Ошибка при получении профиля пользователя: {exc}')
                raise

        return GetUserProfileResult.from_repo_dto(dto=user_profile_repo_dto)
