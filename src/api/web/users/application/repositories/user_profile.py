from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING

from src.shared_kernel.domain.abstract_repo import AbstractRepo


if TYPE_CHECKING:
    from src.api.web.users.application.repo_dto.user_profile import UsersRepoOutput


class UserProfileForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_user_profile(self, user_id: int) -> UsersRepoOutput:
        """Получение профиля пользователя."""
