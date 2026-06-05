from dataclasses import dataclass

from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetRegionParentsQuery(Query):
    pass
