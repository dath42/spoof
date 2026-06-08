from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, ClassVar

from sqlalchemy import Row, and_, func, select
from sqlalchemy.orm import InstrumentedAttribute

from src.api.web.tariffication.application.actions.get_regions.sorting_enum import RegionsSortingEnum
from src.api.web.tariffication.application.repo_dto.regions import (
    RegionForListRepoDTO,
    RegionParentRepoDTO,
    RegionParentsRepoOutput,
    RegionsRepoOutput,
)
from src.api.web.tariffication.application.repositories.regions import RegionsForReadAbstractRepo
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.exceptions import NestingDepthError
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import Region
from src.tariffication.domain.enums import RegionTypesEnum


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.regions import GetRegionParentsRepoInput, GetRegionsRepoInput


class RegionsForReadAlchemyRepo(RegionsForReadAbstractRepo, AlchemyBaseRepo):
    REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR: ClassVar[set[RegionTypesEnum]] = {
        RegionTypesEnum.DISTRICT,
        RegionTypesEnum.CITY,
        RegionTypesEnum.TOWN,
    }
    REGIONS_SORTING_MAP: ClassVar[dict[RegionsSortingEnum, InstrumentedAttribute]] = {
        RegionsSortingEnum.CODE: Region.id,
        RegionsSortingEnum.NAME: Region.name,
    }

    async def get_region_parents(self, dto: GetRegionParentsRepoInput) -> RegionParentsRepoOutput:
        stmt = select(
            Region.id,
            Region.name,
            Region.region_id,
            Region.type,
        ).order_by(Region.id)

        async with self.session_manager.use_session() as session:
            result_rows = (await session.execute(stmt)).all()

        children_ids_by_parent: dict[int | None, list[int]] = defaultdict(list)
        row_by_id: dict[int, Row] = {}
        for row in result_rows:
            row_by_id[row.id] = row
            children_ids_by_parent[row.region_id].append(row.id)

        return RegionParentsRepoOutput(
            regions=tuple(
                self._fill_region_parents_nested_structure(
                    region_id=root_region_id,
                    row_by_id=row_by_id,
                    children_ids_by_parent=children_ids_by_parent,
                    max_nesting_depth=dto.max_nesting_depth,
                )
                for root_region_id in children_ids_by_parent[None]
            ),
        )

    def _fill_region_parents_nested_structure(
        self,
        region_id: int,
        row_by_id: dict[int, Row],
        children_ids_by_parent: dict[int | None, list[int]],
        max_nesting_depth: int,
        depth: int = 0,
    ) -> RegionParentRepoDTO:
        """Рекурсивно заполняет структуру вложенных папок регионов."""
        if depth > max_nesting_depth:
            raise NestingDepthError(f'Превышена максимальная глубина вложенности регионов: {region_id=}')

        row = row_by_id[region_id]
        return RegionParentRepoDTO(
            id=row.id,
            name=row.name,
            # к выбору разрешены регионы уровня "район" и мельче:
            is_allowed_for_query=row.type in self.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR,
            regions=tuple(
                self._fill_region_parents_nested_structure(
                    region_id=child_id,
                    row_by_id=row_by_id,
                    children_ids_by_parent=children_ids_by_parent,
                    max_nesting_depth=max_nesting_depth,
                    depth=depth + 1,
                )
                for child_id in children_ids_by_parent[region_id]
            ),
        )

    async def get_regions(self, dto: GetRegionsRepoInput) -> RegionsRepoOutput:
        search_filters = []
        if dto.parent_id:
            search_filters.append(Region.region_id == dto.parent_id)
        if dto.search_str:
            search_filters.append(Region.name.icontains(dto.search_str.strip(), autoescape=True))

        base_stmt = select(Region.id, Region.name).where(and_(True, *search_filters))

        sorting_expressions = alchemy_sorter(dto.sort_fields, self.REGIONS_SORTING_MAP)
        sorted_stmt = base_stmt.order_by(*sorting_expressions, Region.id.asc())
        paginated_stmt = alchemy_paginator(stmt=sorted_stmt, pagination=dto.pagination)

        async with self.session_manager.use_session() as session:
            total_count = await session.scalar(select(func.count()).select_from(base_stmt.subquery()))
            result_rows = (await session.execute(paginated_stmt)).all()

        return RegionsRepoOutput(
            regions=tuple(RegionForListRepoDTO(id=row.id, name=row.name) for row in result_rows),
            total_count=total_count,
        )


class RegionsForReadInMemoryRepo(RegionsForReadAbstractRepo):
    _DTO_SORT_ATTR: ClassVar[dict[RegionsSortingEnum, str]] = {
        RegionsSortingEnum.CODE: 'id',
        RegionsSortingEnum.NAME: 'name',
    }

    def __init__(self) -> None:
        super().__init__()
        self.region_parents_dto: RegionParentsRepoOutput = RegionParentsRepoOutput(regions=tuple())
        self.regions: list[dict[str, int | str | None]] = []

    async def get_region_parents(self, dto: GetRegionParentsRepoInput) -> RegionParentsRepoOutput:
        return self.region_parents_dto

    async def get_regions(self, dto: GetRegionsRepoInput) -> RegionsRepoOutput:
        search_value = dto.search_str.strip().lower() if dto.search_str else None
        filtered = [
            region
            for region in self.regions
            if (dto.parent_id is None or region['parent_id'] == dto.parent_id)
            and (not search_value or search_value in region['name'].lower())
        ]
        sorted_regions = RegionsForReadInMemoryRepo._sort_regions(filtered, dto.sort_fields)
        total_count = len(sorted_regions)
        paginated = RegionsForReadInMemoryRepo._paginate_regions(sorted_regions, dto.pagination)
        return RegionsRepoOutput(
            regions=tuple(RegionForListRepoDTO(id=region['id'], name=region['name']) for region in paginated),
            total_count=total_count,
        )

    @classmethod
    def _sort_regions(
        cls,
        regions: list[dict[str, int | str | None]],
        sort_fields: list[RegionsSortingEnum] | None,
    ) -> list[dict[str, int | str | None]]:
        if not sort_fields:
            return sorted(regions, key=lambda item: item['id'])

        sorted_regions = list(regions)
        for sort_field in reversed(sort_fields):
            original = type(sort_field)(sort_field.original_value)
            attr_name = cls._DTO_SORT_ATTR[original]
            reverse = sort_field.is_descending or False
            sorted_regions.sort(key=lambda item, name=attr_name: item[name], reverse=reverse)
        return sorted_regions

    @staticmethod
    def _paginate_regions(
        regions: list[dict[str, int | str | None]],
        pagination: PageSizePagination,
    ) -> list[dict[str, int | str | None]]:
        start = pagination.size * (pagination.page - 1)
        return regions[start : start + pagination.size]
