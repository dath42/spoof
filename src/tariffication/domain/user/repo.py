from abc import abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.tariffication.domain.user.repo_dto import CreateUserRepoInput, CreateUserRepoOutput


class UsersAbstractRepo(AbstractRepo):
    @abstractmethod
    async def create(self, dto: CreateUserRepoInput) -> CreateUserRepoOutput:
        """Создание пользователя и линкование его с responsible_person"""

    @abstractmethod
    async def exists_responsible_person(self, email: str) -> bool:
        """Проверка существования ответственного лица"""

    @abstractmethod
    async def exists(self, id_: int) -> bool:
        """Проверка существования пользователя"""
