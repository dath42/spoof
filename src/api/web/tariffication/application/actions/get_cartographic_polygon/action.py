from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_cartographic_polygon.result import GetCartographicPolygonResult
from src.api.web.tariffication.application.repo_dto.cartographic_polygons import CartographicPolygonRepoOutput
from src.api.web.tariffication.application.repositories.cartographic_polygons import (
    CartographicPolygonsForReadAbstractRepo,
)
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_cartographic_polygon.query import GetCartographicPolygonQuery


class GetCartographicPolygonAction(AbstractQueryAction[CartographicPolygonsForReadAbstractRepo, None]):
    """Экшен для получения детальной информации по картографическому полигону"""

    async def execute_query(self, query: GetCartographicPolygonQuery) -> GetCartographicPolygonResult:
        async with self.uow.use_session():
            try:
                cartographic_polygon_repo_dto: CartographicPolygonRepoOutput = (
                    await self.repo.get_cartographic_polygon_by_id(dto=query.to_repo_dto())
                )
            except Exception as exc:
                self.logger.error(f'Ошибка при получении детальной информации по картографическому полигону: {exc}')
                raise

        return GetCartographicPolygonResult.from_repo_dto(dto=cartographic_polygon_repo_dto)
