from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING

from src.shared_kernel.domain.abstract_repo import AbstractRepo


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
        CartographicPolygonParentsRepoOutput,
        CartographicPolygonRepoOutput,
        CartographicPolygonsRepoOutput,
        GetCartographicPolygonParentsRepoInput,
        GetCartographicPolygonRepoInput,
        GetCartographicPolygonsRepoInput,
    )


class CartographicPolygonsForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_cartographic_polygon_by_id(
        self, dto: GetCartographicPolygonRepoInput
    ) -> CartographicPolygonRepoOutput:
        """Получение детальной информации по картографическому полигону."""

    @abstractmethod
    async def get_cartographic_polygon_parents(
        self,
        dto: GetCartographicPolygonParentsRepoInput,
    ) -> CartographicPolygonParentsRepoOutput:
        """Получение папочной структуры картографических полигонов."""

    @abstractmethod
    async def get_cartographic_polygons(self, dto: GetCartographicPolygonsRepoInput) -> CartographicPolygonsRepoOutput:
        """Получение списка картографических полигонов."""
