from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.application.actions.get_railway_stations.result import GetRailwayStationsResult
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema


class RailwayStationSchema(IDSchema, BaseSchema):
    """Схема жд станции"""

    name: str = Field(description='Название ЖД станции', json_schema_extra={'example': 'ЖД станция'})
    esr_code: str = Field(description='Код ЕСР (Единая сетевая разметка)', json_schema_extra={'example': '193504'})


class GetRailwayStationsResponse(OutputSchema):
    """Схема ответа получения списка ЖД станций"""

    railway_stations: list[RailwayStationSchema] = Field(description='ЖД станции')
    total_count: int = Field(description='Количество элементов', json_schema_extra={'example': 1})

    @classmethod
    def from_result(cls, dto: GetRailwayStationsResult) -> GetRailwayStationsResponse:
        return cls(
            railway_stations=[
                RailwayStationSchema(
                    id=railway_station.id,
                    name=railway_station.name,
                    esr_code=railway_station.esr_code,
                )
                for railway_station in dto.railway_stations
            ],
            total_count=dto.total_count,
        )
