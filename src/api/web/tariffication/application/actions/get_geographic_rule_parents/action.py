from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_geographic_rule_parents.query import (
    GetGeographicRuleParentsQuery,
)
from src.api.web.tariffication.application.actions.get_geographic_rule_parents.result import (
    GetGeographicRuleParentsResult,
)
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.tariffication.application.repo_dto.geographic_rules import GetGeographicRuleParentsRepoInput
from src.api.web.tariffication.application.repositories.geographic_rules import GeographicRulesForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.geographic_rules import GeographicRuleParentsRepoOutput


class GetGeographicRuleParentsAction(
    AbstractQueryAction[GeographicRulesForReadAbstractRepo, TarifficationApiApplicationConfig],
):
    config: TarifficationApiApplicationConfig

    async def execute_query(self, query: GetGeographicRuleParentsQuery) -> GetGeographicRuleParentsResult:
        async with self.uow.use_session():
            try:
                region_parents_dto: GeographicRuleParentsRepoOutput = await self.repo.get_geographic_rule_parents(
                    dto=GetGeographicRuleParentsRepoInput(max_nesting_depth=self.config.max_nesting_depth)
                )
            except Exception:
                self.logger.error('Ошибка при получении папочной структуры географических правил')
                raise

        return GetGeographicRuleParentsResult.from_repo_dto(dto=region_parents_dto)
