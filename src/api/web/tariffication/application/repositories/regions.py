from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING

from src.shared_kernel.domain.abstract_repo import AbstractRepo


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.regions import (
        GetRegionParentsRepoInput,
        GetRegionsRepoInput,
        RegionParentsRepoOutput,
        RegionsRepoOutput,
    )


class RegionsForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_region_parents(self, dto: GetRegionParentsRepoInput) -> RegionParentsRepoOutput:
        """Получение папочной структуры регионов"""

    @abstractmethod
    async def get_regions(self, dto: GetRegionsRepoInput) -> RegionsRepoOutput:
        """Получение списка регионов"""
