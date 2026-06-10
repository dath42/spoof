from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING

from src.shared_kernel.domain.abstract_repo import AbstractRepo


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.product_groups import (
        GetProductGroupParentsRepoInput,
        GetProductGroupRepoInput,
        GetProductGroupsRepoInput,
        ProductGroupParentsRepoOutput,
        ProductGroupRepoOutput,
        ProductGroupsRepoOutput,
    )


class ProductGroupsForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_product_group_by_id(self, dto: GetProductGroupRepoInput) -> ProductGroupRepoOutput:
        """Получение детальной информации по группе товаров"""

    @abstractmethod
    async def get_product_groups(self, dto: GetProductGroupsRepoInput) -> ProductGroupsRepoOutput:
        """Получение списка групп товаров"""

    @abstractmethod
    async def get_product_group_parents(self, dto: GetProductGroupParentsRepoInput) -> ProductGroupParentsRepoOutput:
        """Получение папочной структуры групп товаров."""
