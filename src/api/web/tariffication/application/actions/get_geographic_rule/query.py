from dataclasses import dataclass

from src.api.web.tariffication.application.repo_dto.geographic_rules import GetGeographicRuleRepoInput
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetGeographicRuleQuery(Query):
    id: int

    def to_repo_dto(self) -> GetGeographicRuleRepoInput:
        return GetGeographicRuleRepoInput(id=self.id)
