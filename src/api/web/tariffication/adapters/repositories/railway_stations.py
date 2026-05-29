from collections import defaultdict
from dataclasses import dataclass

from sqlalchemy import select

from src.api.web.tariffication.application.repo_dto.railway_stations import (
    GetRailwayStationParentsRepoOutput,
    RailwayStationParentRepoDTO,
)
from src.api.web.tariffication.application.repositories.railway_stations import RailwayStationsForReadAbstractRepo
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.tariffication.adapters.db.models.reference_books import RailwayStation


class BuildRailwayStationParentsTreeMixin:
    def build_railway_station_parents_tree(
        self,
        children_by_parent_id: dict[int | None, list],
        parent_id: int | None,
    ) -> list[RailwayStationParentRepoDTO]:
        return [
            RailwayStationParentRepoDTO(
                id=row.id,
                name=row.name,
                children=self.build_railway_station_parents_tree(children_by_parent_id, row.id),
            )
            for row in children_by_parent_id.get(parent_id, [])
        ]


class RailwayStationsForReadAlchemyRepo(
    BuildRailwayStationParentsTreeMixin,
    RailwayStationsForReadAbstractRepo,
    AlchemyBaseRepo,
):
    async def get_railway_station_parents(self) -> GetRailwayStationParentsRepoOutput:
        async with self.session_manager.use_session() as session:
            railway_stations = (
                await session.execute(
                    select(
                        RailwayStation.id,
                        RailwayStation.name,
                        RailwayStation.railway_station_id,
                    ).where(RailwayStation.is_archived.is_(False)),
                )
            ).all()

        children_by_parent_id: dict[int | None, list] = defaultdict(list)
        for railway_station in railway_stations:
            children_by_parent_id[railway_station.railway_station_id].append(railway_station)

        for children in children_by_parent_id.values():
            children.sort(key=lambda row: row.name.casefold())

        return GetRailwayStationParentsRepoOutput(
            parents=self.build_railway_station_parents_tree(children_by_parent_id, None),
        )


@dataclass(frozen=True)
class _InMemoryRailwayStationRow:
    id: int
    name: str
    railway_station_id: int | None
    is_archived: bool


class RailwayStationsForReadInMemoryRepo(BuildRailwayStationParentsTreeMixin, RailwayStationsForReadAbstractRepo):
    """In-memory реализация RailwayStationsForReadAbstractRepo для unit-тестов."""

    def __init__(self) -> None:
        super().__init__()
        self._railway_stations: list[_InMemoryRailwayStationRow] = []
        self._railway_station_next_id = 1
        self._railway_station_get_error: Exception | None = None

    def configure_get_error(self, error: Exception | None) -> None:
        self._railway_station_get_error = error

    def add_station(
        self,
        *,
        name: str,
        railway_station_id: int | None = None,
        is_archived: bool = False,
    ) -> int:
        station_id = self._railway_station_next_id
        self._railway_station_next_id += 1
        self._railway_stations.append(
            _InMemoryRailwayStationRow(
                id=station_id,
                name=name,
                railway_station_id=railway_station_id,
                is_archived=is_archived,
            ),
        )
        return station_id

    async def get_railway_station_parents(self) -> GetRailwayStationParentsRepoOutput:
        if self._railway_station_get_error is not None:
            raise self._railway_station_get_error

        children_by_parent_id: dict[int | None, list[_InMemoryRailwayStationRow]] = defaultdict(list)
        for row in self._railway_stations:
            if row.is_archived:
                continue
            children_by_parent_id[row.railway_station_id].append(row)

        for children in children_by_parent_id.values():
            children.sort(key=lambda row: row.name.casefold())

        return GetRailwayStationParentsRepoOutput(
            parents=self.build_railway_station_parents_tree(children_by_parent_id, None),
        )
