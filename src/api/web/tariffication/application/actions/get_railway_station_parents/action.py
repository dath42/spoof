from src.api.web.tariffication.application.actions.get_railway_station_parents.query import (
    GetRailwayStationParentsQuery,
)
from src.api.web.tariffication.application.actions.get_railway_station_parents.result import (
    GetRailwayStationParentsResult,
    RailwayStationParentDTO,
)
from src.api.web.tariffication.application.repo_dto.railway_stations import (
    GetRailwayStationParentsRepoOutput,
    RailwayStationParentRepoDTO,
)
from src.api.web.tariffication.application.repositories.railway_stations import RailwayStationsForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


class GetRailwayStationParentsAction(AbstractQueryAction[RailwayStationsForReadAbstractRepo, None]):
    """Экшен для получения папочной структуры ЖД станций"""

    async def execute_query(self, query: GetRailwayStationParentsQuery) -> GetRailwayStationParentsResult:
        try:
            async with self.uow.use_session():
                result = await self.repo.get_railway_station_parents()
        except Exception:
            self.logger.error('При получении папочной структуры ЖД станций произошла ошибка')
            raise
        return self._build_result(result)

    def _build_result(self, dto: GetRailwayStationParentsRepoOutput) -> GetRailwayStationParentsResult:
        return GetRailwayStationParentsResult(
            parents=[
                RailwayStationParentDTO(
                    id=parent.id,
                    name=parent.name,
                    children=self._build_children(parent),
                )
                for parent in dto.parents
            ]
        )

    def _build_children(self, dto: RailwayStationParentRepoDTO) -> list[RailwayStationParentDTO]:
        return [
            RailwayStationParentDTO(
                id=child.id,
                name=child.name,
                children=self._build_children(child),
            )
            for child in dto.children
        ]
