from __future__ import annotations

import re
from collections import defaultdict
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import joinedload, load_only

from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
    CartographicPolygonDeliveryPlaceRepoDTO,
    CartographicPolygonParentDTO,
    CartographicPolygonParentRepoDTO,
    CartographicPolygonParentsRepoOutput,
    CartographicPolygonRepoOutput,
)
from src.api.web.tariffication.application.repositories.cartographic_polygons import (
    CartographicPolygonsForReadAbstractRepo,
)
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.application.exceptions import NestingDepthError
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.extra_services_rates import CartographicPolygon, CartographicPolygonParent
from src.tariffication.adapters.db.models.reference_books import Region


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
        GetCartographicPolygonParentsRepoInput,
        GetCartographicPolygonRepoInput,
    )


class CartographicPolygonsForReadAlchemyRepo(CartographicPolygonsForReadAbstractRepo, AlchemyBaseRepo):
    async def get_cartographic_polygon_by_id(
        self, dto: GetCartographicPolygonRepoInput
    ) -> CartographicPolygonRepoOutput:
        stmt = (
            sa.select(CartographicPolygon)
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
            except sa.exc.NoResultFound as exc:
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
        stmt = sa.select(
            CartographicPolygonParent.id,
            CartographicPolygonParent.name,
            CartographicPolygonParent.parent_id,
        ).order_by(CartographicPolygonParent.id)

        async with self.session_manager.use_session() as session:
            result_rows = (await session.execute(stmt)).all()

        children_ids_by_parent: dict[int | None, list[int]] = defaultdict(list)
        row_by_id: dict[int, sa.Row] = {}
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

    @staticmethod
    def _parse_polygon_string(polygon: str) -> tuple[tuple[str, str], ...]:
        """Парсит стоку координатных точек в список, состоящий из отдельных пар [широта, долгота]."""
        # удаляем все возможные пробелы:
        polygon_without_spaces = re.sub(r'\s+', '', polygon)
        # находим все пары координат:
        coordinate_pairs: list[str] = re.findall(r'\[([^,]+),([^\]]+)\]', polygon_without_spaces)

        return tuple((longitude, latitude) for longitude, latitude in coordinate_pairs)


class CartographicPolygonsForReadInMemoryRepo(CartographicPolygonsForReadAbstractRepo):
    def __init__(self) -> None:
        super().__init__()
        self.cartographic_polygon_dto_list: list[CartographicPolygonRepoOutput] = []
        self.cartographic_polygon_parents_dto: CartographicPolygonParentsRepoOutput = (
            CartographicPolygonParentsRepoOutput(parents=[])
        )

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
