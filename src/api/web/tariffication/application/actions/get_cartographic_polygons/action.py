from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_cartographic_polygons.result import GetCartographicPolygonsResult
from src.api.web.tariffication.application.repositories.cartographic_polygons import (
    CartographicPolygonsForReadAbstractRepo,
)
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_cartographic_polygons.query import (
        GetCartographicPolygonsQuery,
    )
    from src.api.web.tariffication.application.repo_dto.cartographic_polygons import CartographicPolygonsRepoOutput


class GetCartographicPolygonsAction(AbstractQueryAction[CartographicPolygonsForReadAbstractRepo, None]):
    async def execute_query(self, query: GetCartographicPolygonsQuery) -> GetCartographicPolygonsResult:
        async with self.uow.use_session():
            try:
                cartographic_polygons_repo_dto: CartographicPolygonsRepoOutput = (
                    await self.repo.get_cartographic_polygons(dto=query.to_repo_dto())
                )
            except Exception as exc:
                self.logger.error(f'Ошибка при получении списка картографических полигонов: {exc}')
                raise

        return GetCartographicPolygonsResult.from_repo_dto(dto=cartographic_polygons_repo_dto)
