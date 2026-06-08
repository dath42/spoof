from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_regions.query import GetRegionsQuery
from src.api.web.tariffication.application.actions.get_regions.result import GetRegionsResult
from src.api.web.tariffication.application.repositories.regions import RegionsForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_regions.query import GetRegionsQuery
    from src.api.web.tariffication.application.repo_dto.regions import RegionsRepoOutput


class GetRegionsAction(AbstractQueryAction[RegionsForReadAbstractRepo, None]):
    async def execute_query(self, query: GetRegionsQuery) -> GetRegionsResult:
        async with self.uow.use_session():
            try:
                regions_dto: RegionsRepoOutput = await self.repo.get_regions(query.to_repo_dto())
            except Exception:
                self.logger.error('Ошибка при получении списка регионов')
                raise

        return GetRegionsResult.from_repo_dto(dto=regions_dto)
