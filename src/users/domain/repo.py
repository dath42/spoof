from abc import abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo


class UsersAbstractRepo(AbstractRepo):
    @abstractmethod
    async def update_permissions(self):
        """Обновление списка разрешений, которые предварительно были указаны в PermissionDomains"""

    @abstractmethod
    async def create_superuser(self, email: str, password_hash: str) -> int:
        """Создание пользователя с ролью Администратор"""


class PasswordHasherAbstractRepo(AbstractRepo):
    @abstractmethod
    def is_valid(self, value: str, hash_string: str) -> bool:
        """Проверка строки на совпадение с хэшем"""

    @abstractmethod
    def hash(self, value: str) -> str:
        """Создание хэша из строки"""
