from dataclasses import dataclass

from src.api.web.tariffication.application.repo_dto.product_groups import GetProductGroupRepoInput
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetProductGroupQuery(Query):
    id: int

    def to_repo_dto(self) -> GetProductGroupRepoInput:
        return GetProductGroupRepoInput(id=self.id)
