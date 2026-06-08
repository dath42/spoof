from dataclasses import dataclass

from src.api.web.tariffication.application.repo_dto.cartographic_polygons import GetCartographicPolygonRepoInput
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetCartographicPolygonQuery(Query):
    id: int

    def to_repo_dto(self) -> GetCartographicPolygonRepoInput:
        return GetCartographicPolygonRepoInput(id=self.id)
