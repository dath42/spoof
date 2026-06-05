from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_region_parents.query import GetRegionParentsQuery
from src.api.web.tariffication.application.actions.get_region_parents.result import GetRegionParentsResult
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.tariffication.application.repo_dto.regions import GetRegionParentsRepoInput
from src.api.web.tariffication.application.repositories.regions import RegionsForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.regions import RegionParentsRepoOutput


class GetRegionParentsAction(
    AbstractQueryAction[RegionsForReadAbstractRepo, TarifficationApiApplicationConfig],
):
    config: TarifficationApiApplicationConfig

    async def execute_query(self, query: GetRegionParentsQuery) -> GetRegionParentsResult:
        async with self.uow.use_session():
            try:
                region_parents_dto: RegionParentsRepoOutput = await self.repo.get_region_parents(
                    dto=GetRegionParentsRepoInput(max_nesting_depth=self.config.max_nesting_depth)
                )
            except Exception:
                self.logger.error('Ошибка при получении папочной структуры регионов')
                raise

        return GetRegionParentsResult.from_repo_dto(dto=region_parents_dto)
