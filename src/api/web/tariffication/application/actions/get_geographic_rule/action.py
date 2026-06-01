from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_geographic_rule.result import GetGeographicRuleResult
from src.api.web.tariffication.application.repo_dto.geographic_rules import GeographicRuleRepoOutput
from src.api.web.tariffication.application.repositories.geographic_rules import GeographicRulesForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_geographic_rule.query import GetGeographicRuleQuery


class GetGeographicRuleAction(AbstractQueryAction[GeographicRulesForReadAbstractRepo, None]):
    """Экшен для получения детальной информации по географическому правилу"""

    async def execute_query(self, query: GetGeographicRuleQuery) -> GetGeographicRuleResult:
        async with self.uow.use_session():
            try:
                geographic_rule_repo_dto: GeographicRuleRepoOutput = await self.repo.get_geographic_rule_by_id(
                    dto=query.to_repo_dto(),
                )
            except Exception as exc:
                self.logger.error(f'Ошибка при получении детальной информации по географическому правилу: {exc}')
                raise

        return GetGeographicRuleResult.from_repo_dto(dto=geographic_rule_repo_dto)
