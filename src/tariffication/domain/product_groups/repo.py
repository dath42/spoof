from abc import abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.tariffication.domain.product_groups.repo_dto import (
    CreateProductGroupParentRepoInput,
    CreateProductGroupRepoInput,
    ProductGroupParentRepoOutput,
    ProductGroupRepoOutput,
    UpdateProductGroupRepoInput,
    UpdateProductGroupRepoOutput,
    UpdateProductGroupParentRepoInput,
)


class ProductGroupsAbstractRepo(AbstractRepo):
    """Абстрактный репозиторий групп товаров"""

    async def get_by_id(self, product_group_id: int) -> ProductGroupRepoOutput:
        """Получение группы товаров по id"""

    @abstractmethod
    async def create(self, dto: CreateProductGroupRepoInput) -> ProductGroupRepoOutput:
        """Создание группы товаров"""

    @abstractmethod
    async def update(self, dto: UpdateProductGroupRepoInput) -> UpdateProductGroupRepoOutput:
        """Обновление группы товаров"""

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

    @abstractmethod
    async def get_product_group_parent(self, parent_id: int) -> ProductGroupParentRepoOutput:
        """Получение папки группы товаров по id"""

    @abstractmethod
    async def create_parent(self, dto: CreateProductGroupParentRepoInput) -> ProductGroupParentRepoOutput:
        """Создание папки группы товаров"""

    @abstractmethod
    async def update_parent(self, dto: UpdateProductGroupParentRepoInput) -> ProductGroupParentRepoOutput:
        """Обновление папки группы товаров"""
