from abc import abstractmethod
from uuid import UUID

from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.users.application.repo.dto import (
    DigitalProfileRepoOutput,
    GetSessionRepoOutput,
    LoginRepoInput,
    LoginRepoOutput,
)


class DigitalProfileAbstractRepo(AbstractRepo):
    @abstractmethod
    async def login(self, code: str, redirect_uri: str) -> DigitalProfileRepoOutput:
        """Авторизация посредством цифрового профиля"""

    @abstractmethod
    async def refresh(self, refresh_token: str, redirect_uri: str | None = None) -> DigitalProfileRepoOutput:
        """Обновление токена посредством цифрового профиля"""


class UsersAbstractRepo(AbstractRepo):
    @abstractmethod
    async def update_permissions(self):
        """Обновление списка разрешений, которые предварительно были указаны в PermissionDomains"""

    @abstractmethod
    async def create_superuser(self, email: str, password_hash: str) -> int:
        """Создание пользователя с ролью Администратор"""

    @abstractmethod
    async def login(self, user_data: LoginRepoInput) -> LoginRepoOutput:
        """Авторизация пользователя"""

    @abstractmethod
    async def get_session(self, session_token: UUID) -> GetSessionRepoOutput | None:
        """Получение данных сессии по токену сессии"""

    @abstractmethod
    async def revoke_session(self, session_id: int) -> None:
        """Перевод сессии в статус REVOKED"""

    @abstractmethod
    async def cleanup_sessions(self) -> list[GetSessionRepoOutput]:
        """Удаление устеревших сессий"""

    @abstractmethod
    async def expire_sessions(self) -> list[GetSessionRepoOutput]:
        """Обновление статуса для сессий с истёкшим сроком жизни"""


class PasswordHasherAbstractRepo(AbstractRepo):
    @abstractmethod
    def is_valid(self, value: str, hash_string: str) -> bool:
        """Проверка строки на совпадение с хэшем"""

    @abstractmethod
    def hash(self, value: str) -> str:
        """Создание хэша из строки"""
