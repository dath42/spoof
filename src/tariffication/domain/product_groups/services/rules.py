from src.shared_kernel.domain.abstract_rules import AbstractDomainServiceRule
from src.shared_kernel.domain.exceptions import AlreadyExistsException, InvalidDataException, NotFoundException
from src.tariffication.domain.product_groups.repo import ProductGroupsAbstractRepo


class ProductGroupWithParentAndNomenclaturesNotExists(AbstractDomainServiceRule):
    exception_class = AlreadyExistsException
    exception_code = 'PRODUCT_GROUP_WITH_PARENT_AND_NOMENCLATURES_NOT_EXISTS'

    def __init__(
        self,
        name: str,
        parent_id: int | None,
        nomenclature_ids: tuple[int, ...],
        repo: ProductGroupsAbstractRepo,
    ):
        self.name = name
        self.parent_id = parent_id
        self.repo = repo
        self.nomenclature_ids = nomenclature_ids

    @property
    def details(self) -> dict[str, str | int | tuple[int, ...] | None]:
        return {'name': self.name, 'parent_id': self.parent_id, 'nomenclature_ids': self.nomenclature_ids}

    async def is_broken(self) -> bool:
        if self.parent_id is None:
            return False
        result = await self.repo.is_product_group_with_parent_and_nomenclatures_exists(
            name=self.name,
            parent_id=self.parent_id,
            nomenclature_ids=set(self.nomenclature_ids),
        )
        return result.is_exist

    @property
    def message(self) -> str:
        return (
            f'В папке parent_id={self.parent_id} уже есть группа товаров с наименованием {self.name} '
            f'с привязанными номенклатурами id={self.nomenclature_ids}.'
        )


class NomenclaturesExist(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'NOMENCLATURES_EXIST'

    def __init__(self, nomenclature_ids: tuple[int, ...], repo: ProductGroupsAbstractRepo):
        self.nomenclature_ids = nomenclature_ids
        self.repo = repo
        self._missing_ids: list[int] | None = None

    @property
    def details(self) -> dict[str, list[int] | None]:
        return {'nomenclature_ids': self._missing_ids}

    async def is_broken(self) -> bool:
        result = await self.repo.is_nomenclatures_exists(self.nomenclature_ids)
        if result.is_exist:
            return False

        if result.missing_ids:
            self._missing_ids = list(result.missing_ids)
        return True

    @property
    def message(self) -> str:
        return f'Номенклатуры id={self._missing_ids} не найдены'


class ProductGroupParentNotMaximumNestedDepth(AbstractDomainServiceRule):
    exception_class = InvalidDataException
    exception_code = 'PRODUCT_GROUP_PARENT_NOT_MAXIMUM_NESTED_DEPTH'

    def __init__(self, parent_id: int, nested_depth: int, max_nesting_depth: int):
        self.parent_id = parent_id
        self.nested_depth = nested_depth
        self.max_nesting_depth = max_nesting_depth

    @property
    def details(self) -> dict[str, int]:
        return {'parent_id': self.parent_id, 'nested_depth': self.nested_depth}

    async def is_broken(self) -> bool:
        return self.nested_depth >= self.max_nesting_depth

    @property
    def message(self) -> str:
        return (
            f'Невозможно разместить новую папку внутри папки id={self.parent_id}.'
            f' Достигнут максимальный уровень вложенности'
        )
