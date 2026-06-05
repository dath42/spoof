from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_cartographic_polygon_parents.query import (
    GetCartographicPolygonParentsQuery,
)
from src.api.web.tariffication.application.actions.get_cartographic_polygon_parents.result import (
    GetCartographicPolygonParentsResult,
)
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.tariffication.application.repo_dto.cartographic_polygons import GetCartographicPolygonParentsRepoInput
from src.api.web.tariffication.application.repositories.cartographic_polygons import (
    CartographicPolygonsForReadAbstractRepo,
)
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
        CartographicPolygonParentsRepoOutput,
    )


class GetCartographicPolygonParentsAction(
    AbstractQueryAction[CartographicPolygonsForReadAbstractRepo, TarifficationApiApplicationConfig],
):
    config: TarifficationApiApplicationConfig

    async def execute_query(self, query: GetCartographicPolygonParentsQuery) -> GetCartographicPolygonParentsResult:
        async with self.uow.use_session():
            try:
                region_parents_dto: CartographicPolygonParentsRepoOutput = (
                    await self.repo.get_cartographic_polygon_parents(
                        dto=GetCartographicPolygonParentsRepoInput(max_nesting_depth=self.config.max_nesting_depth),
                    )
                )
            except Exception:
                self.logger.error('Ошибка при получении папочной структуры картографических полигонов')
                raise

        return GetCartographicPolygonParentsResult.from_repo_dto(dto=region_parents_dto)
