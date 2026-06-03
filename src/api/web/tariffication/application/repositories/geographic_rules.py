from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING

from src.shared_kernel.domain.abstract_repo import AbstractRepo


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.geographic_rules import (
        GeographicRuleParentsRepoOutput,
        GeographicRuleRepoOutput,
        GetGeographicRuleParentsRepoInput,
        GetGeographicRuleRepoInput,
    )


class GeographicRulesForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_geographic_rule_by_id(self, dto: GetGeographicRuleRepoInput) -> GeographicRuleRepoOutput:
        """Получение детальной информации по географическому правилу."""

    @abstractmethod
    async def get_geographic_rule_parents(
        self,
        dto: GetGeographicRuleParentsRepoInput,
    ) -> GeographicRuleParentsRepoOutput:
        """Получение папочной структуры географических правил."""
