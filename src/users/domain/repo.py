from abc import abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo


class UsersAbstractRepo(AbstractRepo):
    @abstractmethod
    async def update_permissions(self):
        """Обновление списка разрешений, которые предварительно были указаны в PermissionDomains"""
