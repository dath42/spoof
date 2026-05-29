from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.application.actions.get_railway_station_parents.result import (
    GetRailwayStationParentsResult,
    RailwayStationParentDTO,
)
from src.api.web.tariffication.common_schemas import ReadParentSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetRailwayStationParentsResponse(OutputSchema):
    """Схема ответа получения папочной структуры ЖД станций"""

    parents: list[ReadParentSchema] = Field(description='ЖД станции')

    @classmethod
    def from_result(cls, dto: GetRailwayStationParentsResult) -> GetRailwayStationParentsResponse:
        return cls(
            parents=[
                ReadParentSchema(
                    id=parent.id,
                    name=parent.name,
                    children=cls._build_children(parent),
                )
                for parent in dto.parents
            ],
        )

    @classmethod
    def _build_children(cls, dto: RailwayStationParentDTO) -> list[ReadParentSchema]:
        return [
            ReadParentSchema(
                id=child.id,
                name=child.name,
                children=cls._build_children(dto=child),
            )
            for child in dto.children
        ]
