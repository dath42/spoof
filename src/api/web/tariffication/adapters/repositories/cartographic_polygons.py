from __future__ import annotations

import re
from collections import defaultdict
from typing import TYPE_CHECKING, ClassVar

from sqlalchemy import Row, and_, func, or_, select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import InstrumentedAttribute, joinedload, load_only

from src.api.web.tariffication.application.actions.get_cartographic_polygons.sorting_enum import (
    CartographicPolygonsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
    CartographicPolygonDeliveryPlaceRepoDTO,
    CartographicPolygonForListRepoDTO,
    CartographicPolygonParentDTO,
    CartographicPolygonParentRepoDTO,
    CartographicPolygonParentsRepoOutput,
    CartographicPolygonRepoOutput,
    CartographicPolygonsRepoOutput,
)
from src.api.web.tariffication.application.repositories.cartographic_polygons import (
    CartographicPolygonsForReadAbstractRepo,
)
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.exceptions import NestingDepthError
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.extra_services_rates import CartographicPolygon, CartographicPolygonParent
from src.tariffication.adapters.db.models.reference_books import Region


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
        GetCartographicPolygonParentsRepoInput,
        GetCartographicPolygonRepoInput,
        GetCartographicPolygonsRepoInput,
    )


class CartographicPolygonsForReadAlchemyRepo(CartographicPolygonsForReadAbstractRepo, AlchemyBaseRepo):
    _CARTOGRAPHIC_POLYGONS_SORTING_MAP: ClassVar[dict[CartographicPolygonsSortingEnum, InstrumentedAttribute]] = {
        CartographicPolygonsSortingEnum.CODE: CartographicPolygon.id,
        CartographicPolygonsSortingEnum.NAME: CartographicPolygon.name,
        CartographicPolygonsSortingEnum.REGION: Region.name,
        CartographicPolygonsSortingEnum.PRIORITY: CartographicPolygon.priority,
    }

    async def get_cartographic_polygon_by_id(
        self, dto: GetCartographicPolygonRepoInput
    ) -> CartographicPolygonRepoOutput:
        stmt = (
            select(CartographicPolygon)
            .where(CartographicPolygon.id == dto.id)
            .options(
                joinedload(CartographicPolygon.region).load_only(Region.id, Region.name),
                joinedload(CartographicPolygon.parent).load_only(
                    CartographicPolygonParent.id, CartographicPolygonParent.name
                ),
                load_only(
                    CartographicPolygon.id,
                    CartographicPolygon.name,
                    CartographicPolygon.priority,
                    CartographicPolygon.polygon,
                    CartographicPolygon.is_archived,
                ),
            )
        )
        async with self.session_manager.use_session() as session:
            result = await session.execute(stmt)
            try:
                repo_cartographic_polygon: CartographicPolygon = result.scalar_one()
            except NoResultFound as exc:
                raise NotFoundException(f'Картографический полигон id: {dto.id} не найден.') from exc

            return CartographicPolygonRepoOutput(
                id=repo_cartographic_polygon.id,
                name=repo_cartographic_polygon.name,
                priority=repo_cartographic_polygon.priority,
                polygon=self._parse_polygon_string(repo_cartographic_polygon.polygon),
                is_archived=repo_cartographic_polygon.is_archived,
                delivery_place=CartographicPolygonDeliveryPlaceRepoDTO(
                    id=repo_cartographic_polygon.region.id,
                    name=repo_cartographic_polygon.region.name,
                ),
                parent=CartographicPolygonParentRepoDTO(
                    id=repo_cartographic_polygon.parent.id,
                    name=repo_cartographic_polygon.parent.name,
                )
                if repo_cartographic_polygon.parent
                else None,
            )

    async def get_cartographic_polygon_parents(
        self,
        dto: GetCartographicPolygonParentsRepoInput,
    ) -> CartographicPolygonParentsRepoOutput:
        stmt = select(
            CartographicPolygonParent.id,
            CartographicPolygonParent.name,
            CartographicPolygonParent.parent_id,
        ).order_by(CartographicPolygonParent.id)

        async with self.session_manager.use_session() as session:
            result_rows = (await session.execute(stmt)).all()

        children_ids_by_parent: dict[int | None, list[int]] = defaultdict(list)
        row_by_id: dict[int, Row] = {}
        for row in result_rows:
            row_by_id[row.id] = row
            children_ids_by_parent[row.parent_id].append(row.id)

        def _to_dto(parent_id: int, depth: int = 0) -> CartographicPolygonParentDTO:
            """Рекурсивно заполняет структуру вложенных папок."""
            if depth > dto.max_nesting_depth:
                raise NestingDepthError(f'Превышена максимальная глубина вложенности папок: {parent_id=}.')

            row = row_by_id[parent_id]
            return CartographicPolygonParentDTO(
                id=row.id,
                name=row.name,
                children=tuple(_to_dto(child_id, depth + 1) for child_id in children_ids_by_parent[parent_id]),
            )

        return CartographicPolygonParentsRepoOutput(
            parents=tuple(_to_dto(root_parent_id) for root_parent_id in children_ids_by_parent[None]),
        )

    async def get_cartographic_polygons(self, dto: GetCartographicPolygonsRepoInput) -> CartographicPolygonsRepoOutput:
        search_filters = []
        if dto.parent_id:
            search_filters.append(CartographicPolygon.parent_id == dto.parent_id)
        if dto.region_id:
            search_filters.append(CartographicPolygon.region_id == dto.region_id)
        if dto.is_archived is not None:
            search_filters.append(CartographicPolygon.is_archived.is_(dto.is_archived))
        if dto.search_str:
            search_filters.append(
                or_(
                    CartographicPolygon.name.icontains(dto.search_str.strip(), autoescape=True),
                    Region.name.icontains(dto.search_str.strip(), autoescape=True),
                ),
            )

        base_stmt = (
            select(CartographicPolygon)
            .where(and_(True, *search_filters))
            .options(
                joinedload(CartographicPolygon.region).load_only(Region.id, Region.name),
                load_only(
                    CartographicPolygon.id,
                    CartographicPolygon.name,
                    CartographicPolygon.priority,
                    CartographicPolygon.is_archived,
                ),
            )
        )
        # Выполняем join таблицы Region, только если реально требуется обращение к ней:
        needs_region_join = any(
            [
                dto.search_str is not None and bool(dto.search_str.strip()),
                dto.sort_fields
                and any(
                    sort_field.original_value == CartographicPolygonsSortingEnum.REGION.value
                    for sort_field in dto.sort_fields
                ),
            ]
        )
        if needs_region_join:
            base_stmt = base_stmt.join(CartographicPolygon.region)

        sorting_expressions = alchemy_sorter(dto.sort_fields, self._CARTOGRAPHIC_POLYGONS_SORTING_MAP)
        sorted_stmt = base_stmt.order_by(*sorting_expressions, CartographicPolygon.created_at.desc())
        paginated_stmt = alchemy_paginator(stmt=sorted_stmt, pagination=dto.pagination)

        async with self.session_manager.use_session() as session:
            total_count = await session.scalar(select(func.count()).select_from(base_stmt.subquery()))
            repo_cartographic_polygons = (await session.execute(paginated_stmt)).scalars()

        return CartographicPolygonsRepoOutput(
            cartographic_polygons=tuple(
                CartographicPolygonForListRepoDTO(
                    id=cartographic_polygon.id,
                    name=cartographic_polygon.name,
                    priority=cartographic_polygon.priority,
                    is_archived=cartographic_polygon.is_archived,
                    delivery_place=CartographicPolygonDeliveryPlaceRepoDTO(
                        id=cartographic_polygon.region.id,
                        name=cartographic_polygon.region.name,
                    ),
                )
                for cartographic_polygon in repo_cartographic_polygons
            ),
            total_count=total_count,
        )

    @staticmethod
    def _parse_polygon_string(polygon: str) -> tuple[tuple[str, str], ...]:
        """Парсит стоку координатных точек в список, состоящий из отдельных пар [широта, долгота]."""
        # удаляем все возможные пробелы:
        polygon_without_spaces = re.sub(r'\s+', '', polygon)
        # находим все пары координат:
        coordinate_pairs: list[str] = re.findall(r'\[([^,]+),([^\]]+)\]', polygon_without_spaces)

        return tuple((longitude, latitude) for longitude, latitude in coordinate_pairs)


class CartographicPolygonsForReadInMemoryRepo(CartographicPolygonsForReadAbstractRepo):
    _DTO_SORT_ATTR: ClassVar[dict[CartographicPolygonsSortingEnum, str]] = {
        CartographicPolygonsSortingEnum.CODE: 'id',
        CartographicPolygonsSortingEnum.NAME: 'name',
        CartographicPolygonsSortingEnum.REGION: 'region_name',
        CartographicPolygonsSortingEnum.PRIORITY: 'priority',
    }

    def __init__(self) -> None:
        super().__init__()
        self.cartographic_polygon_dto_list: list[CartographicPolygonRepoOutput] = []
        self.cartographic_polygon_parents_dto: CartographicPolygonParentsRepoOutput = (
            CartographicPolygonParentsRepoOutput(parents=[])
        )
        self.cartographic_polygons: list[dict[str, str | int | bool | None]] = []

    async def get_cartographic_polygon_by_id(
        self,
        dto: GetCartographicPolygonRepoInput,
    ) -> CartographicPolygonRepoOutput:
        try:
            return next(filter(lambda x: x.id == dto.id, self.cartographic_polygon_dto_list))
        except StopIteration as exc:
            raise NotFoundException(f'Картографический полигон id: {dto.id} не найден.') from exc

    async def get_cartographic_polygon_parents(
        self,
        dto: GetCartographicPolygonParentsRepoInput,
    ) -> CartographicPolygonParentsRepoOutput:
        return self.cartographic_polygon_parents_dto

    async def get_cartographic_polygons(self, dto: GetCartographicPolygonsRepoInput) -> CartographicPolygonsRepoOutput:
        search_value = dto.search_str.strip().lower() if dto.search_str else None
        filtered = [
            cartographic_polygon
            for cartographic_polygon in self.cartographic_polygons
            if (cartographic_polygon['parent_id'] == dto.parent_id)
            and (
                not search_value
                or search_value in cartographic_polygon['name'].lower()
                or search_value in cartographic_polygon['region_name'].lower()
            )
            and (dto.region_id is None or cartographic_polygon['region_id'] == dto.region_id)
            and (dto.is_archived is None or cartographic_polygon['is_archived'] is dto.is_archived)
        ]
        sorted_regions = CartographicPolygonsForReadInMemoryRepo._sort_cartographic_polygons(filtered, dto.sort_fields)
        total_count = len(sorted_regions)
        paginated = CartographicPolygonsForReadInMemoryRepo._paginate_cartographic_polygons(
            sorted_regions,
            dto.pagination,
        )
        return CartographicPolygonsRepoOutput(
            cartographic_polygons=tuple(
                CartographicPolygonForListRepoDTO(
                    id=cartographic_polygon['id'],
                    name=cartographic_polygon['name'],
                    priority=cartographic_polygon['priority'],
                    is_archived=cartographic_polygon['is_archived'],
                    delivery_place=CartographicPolygonDeliveryPlaceRepoDTO(
                        id=cartographic_polygon['region_id'],
                        name=cartographic_polygon['region_name'],
                    ),
                )
                for cartographic_polygon in paginated
            ),
            total_count=total_count,
        )

    @classmethod
    def _sort_cartographic_polygons(
        cls,
        cartographic_polygons: list[dict[str, str | int | bool | None]],
        sort_fields: list[CartographicPolygonsSortingEnum] | None,
    ) -> list[dict[str, int | str | None]]:
        if not sort_fields:
            return sorted(cartographic_polygons, key=lambda item: item['id'])

        sorted_cartographic_polygons = list(cartographic_polygons)
        for sort_field in reversed(sort_fields):
            original = type(sort_field)(sort_field.original_value)
            attr_name = cls._DTO_SORT_ATTR[original]
            reverse = sort_field.is_descending or False
            sorted_cartographic_polygons.sort(key=lambda item, name=attr_name: item[name], reverse=reverse)
        return sorted_cartographic_polygons

    @staticmethod
    def _paginate_cartographic_polygons(
        cartographic_polygons: list[dict[str, str | int | bool | None]],
        pagination: PageSizePagination,
    ) -> list[dict[str, int | str | None]]:
        start = pagination.size * (pagination.page - 1)
        return cartographic_polygons[start : start + pagination.size]
