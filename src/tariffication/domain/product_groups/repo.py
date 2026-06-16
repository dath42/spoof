from abc import abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.tariffication.domain.product_groups.repo_dto import CreateProductGroupRepoInput, ProductGroupRepoOutput


class ProductGroupsAbstractRepo(AbstractRepo):
    """Абстрактный репозиторий групп товаров"""

    @abstractmethod
    async def create(self, dto: CreateProductGroupRepoInput) -> ProductGroupRepoOutput:
        """Создание группы товаров"""

    @abstractmethod
    async def is_product_group_with_parent_and_nomenclatures_exists(
        self,
        name: str,
        parent_id: int,
        nomenclature_ids: set[int],
    ) -> ObjectsExistRepoOutput:
        """Проверка наличия группы товаров в указанной папке  с привязанными номенклатурами"""

    @abstractmethod
    async def is_nomenclatures_exists(self, ids: tuple[int, ...]) -> ObjectsExistRepoOutput:
        """Проверка наличия списка номенклатур"""
