from src.api.web.tariffication.application.actions.get_railway_stations.query import GetRailwayStationsQuery
from src.api.web.tariffication.application.actions.get_railway_stations.result import (
    GetRailwayStationsResult,
    RailwayStationDTO,
)
from src.api.web.tariffication.application.repo_dto.railway_stations import (
    GetRailwayStationsRepoOutput,
)
from src.api.web.tariffication.application.repositories.railway_stations import RailwayStationsForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


class GetRailwayStationsAction(AbstractQueryAction[RailwayStationsForReadAbstractRepo, None]):
    """Экшен для получения списка ЖД станций"""

    async def execute_query(self, query: GetRailwayStationsQuery) -> GetRailwayStationsResult:
        try:
            async with self.uow.use_session():
                result = await self.repo.get_railway_stations(dto=query.to_repo_input())
        except Exception:
            self.logger.error('При получении списка ЖД станций произошла ошибка')
            raise
        return self._build_result(result)

    @staticmethod
    def _build_result(dto: GetRailwayStationsRepoOutput) -> GetRailwayStationsResult:
        return GetRailwayStationsResult(
            railway_stations=tuple(
                RailwayStationDTO(
                    id=railway_station.id,
                    name=railway_station.name,
                    esr_code=railway_station.esr_code,
                )
                for railway_station in dto.railway_stations
            ),
            total_count=dto.total_count,
        )
