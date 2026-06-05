from abc import abstractmethod

from src.api.web.tariffication.application.repo_dto.railway_stations import (
    GetRailwayStationParentsRepoOutput,
    GetRailwayStationsRepoInput,
    GetRailwayStationsRepoOutput,
)
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class RailwayStationsForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_railway_station_parents(self) -> GetRailwayStationParentsRepoOutput:
        """Получение папочной структуры ЖД станций"""

    @abstractmethod
    async def get_railway_stations(self, dto: GetRailwayStationsRepoInput) -> GetRailwayStationsRepoOutput:
        """Получение списка ЖД станций"""
