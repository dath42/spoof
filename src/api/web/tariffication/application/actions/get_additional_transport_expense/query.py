from dataclasses import dataclass

from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    GetAdditionalTransportExpenseRepoInput,
)
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetAdditionalTransportExpenseQuery(Query):
    id: int

    def to_repo_dto(self) -> GetAdditionalTransportExpenseRepoInput:
        return GetAdditionalTransportExpenseRepoInput(id=self.id)
