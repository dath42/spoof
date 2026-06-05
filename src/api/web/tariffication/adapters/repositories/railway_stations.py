from collections import defaultdict
from dataclasses import dataclass
from typing import ClassVar

from sqlalchemy import func, or_, select
from sqlalchemy.orm import InstrumentedAttribute, load_only

from src.api.web.tariffication.application.actions.get_railway_stations.sorting_enum import (
    GetRailwayStationsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.railway_stations import (
    GetRailwayStationParentsRepoOutput,
    GetRailwayStationsRepoInput,
    GetRailwayStationsRepoOutput,
    RailwayStationParentRepoDTO,
    RailwayStationRepoDTO,
)
from src.api.web.tariffication.application.repositories.railway_stations import RailwayStationsForReadAbstractRepo
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.pagination import PageSizePagination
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
    GET_RAILWAY_STATIONS_SORT_MAP: ClassVar[dict[GetRailwayStationsSortingEnum, InstrumentedAttribute]] = {
        GetRailwayStationsSortingEnum.ID: RailwayStation.id,
        GetRailwayStationsSortingEnum.NAME: RailwayStation.name,
        GetRailwayStationsSortingEnum.ESR_CODE: RailwayStation.esr_code,
    }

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

    async def get_railway_stations(self, dto: GetRailwayStationsRepoInput) -> GetRailwayStationsRepoOutput:
        base_stmt = select(
            RailwayStation,
        ).where(
            # Если не передан родитель, то отдаем станции без родителя
            RailwayStation.railway_station_id == dto.parent_id,
            # Не показываем архивные станции, так как такие станции не должны быть использованы
            RailwayStation.is_archived.is_(False),
        )
        if dto.search_str:
            base_stmt = base_stmt.where(
                or_(
                    RailwayStation.name.icontains(dto.search_str, autoescape=True),
                    RailwayStation.esr_code.icontains(dto.search_str, autoescape=True),
                ),
            )

        async with self.session_manager.use_session() as session:
            total_count = await session.scalar(select(func.count()).select_from(base_stmt.subquery()))
            order_exprs = alchemy_sorter(dto.sort_fields, self.GET_RAILWAY_STATIONS_SORT_MAP)
            ordered_stmt = (
                base_stmt.order_by(*order_exprs) if order_exprs else base_stmt.order_by(RailwayStation.id.asc())
            )
            stmt = alchemy_paginator(ordered_stmt, dto.pagination).options(
                load_only(
                    RailwayStation.id,
                    RailwayStation.name,
                    RailwayStation.esr_code,
                )
            )
            railway_stations = (await session.scalars(stmt)).all()
        return GetRailwayStationsRepoOutput(
            railway_stations=tuple(
                RailwayStationRepoDTO(
                    id=railway_station.id,
                    name=railway_station.name,
                    esr_code=railway_station.esr_code,
                )
                for railway_station in railway_stations
            ),
            total_count=total_count,
        )


@dataclass(frozen=True)
class _InMemoryRailwayStationRow:
    id: int
    name: str
    esr_code: str
    railway_station_id: int | None
    is_archived: bool


class RailwayStationsForReadInMemoryRepo(BuildRailwayStationParentsTreeMixin, RailwayStationsForReadAbstractRepo):
    """In-memory реализация RailwayStationsForReadAbstractRepo для unit-тестов."""

    _ROW_SORT_ATTR: ClassVar[dict[GetRailwayStationsSortingEnum, str]] = {
        GetRailwayStationsSortingEnum.ID: 'id',
        GetRailwayStationsSortingEnum.NAME: 'name',
        GetRailwayStationsSortingEnum.ESR_CODE: 'esr_code',
    }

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
        esr_code: str | None = None,
        railway_station_id: int | None = None,
        is_archived: bool = False,
    ) -> int:
        station_id = self._railway_station_next_id
        self._railway_station_next_id += 1
        self._railway_stations.append(
            _InMemoryRailwayStationRow(
                id=station_id,
                name=name,
                esr_code=esr_code or f'{station_id:06d}',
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

    async def get_railway_stations(self, dto: GetRailwayStationsRepoInput) -> GetRailwayStationsRepoOutput:
        if self._railway_station_get_error is not None:
            raise self._railway_station_get_error

        railway_stations = [
            row for row in self._railway_stations if row.railway_station_id == dto.parent_id and not row.is_archived
        ]

        if dto.search_str:
            search_str = dto.search_str.casefold().strip('%')
            railway_stations = [
                row
                for row in railway_stations
                if search_str in row.name.casefold() or search_str in row.esr_code.casefold()
            ]

        sorted_stations = RailwayStationsForReadInMemoryRepo._sort_rows(railway_stations, dto.sort_fields)
        total_count = len(sorted_stations)
        paginated_stations = RailwayStationsForReadInMemoryRepo._paginate_rows(sorted_stations, dto.pagination)

        return GetRailwayStationsRepoOutput(
            railway_stations=tuple(
                RailwayStationRepoDTO(
                    id=row.id,
                    name=row.name,
                    esr_code=row.esr_code,
                )
                for row in paginated_stations
            ),
            total_count=total_count,
        )

    @classmethod
    def _sort_rows(
        cls,
        rows: list[_InMemoryRailwayStationRow],
        sort_fields: list[GetRailwayStationsSortingEnum] | None,
    ) -> list[_InMemoryRailwayStationRow]:
        if not sort_fields:
            return sorted(rows, key=lambda row: row.id)

        sorted_rows = list(rows)
        for sort_field in reversed(sort_fields):
            original = type(sort_field)(sort_field.original_value)
            attr_name = cls._ROW_SORT_ATTR[original]
            reverse = sort_field.is_descending or False
            sorted_rows.sort(key=lambda row, name=attr_name: getattr(row, name), reverse=reverse)
        return sorted_rows

    @staticmethod
    def _paginate_rows(
        rows: list[_InMemoryRailwayStationRow],
        pagination: PageSizePagination,
    ) -> list[_InMemoryRailwayStationRow]:
        start = pagination.size * (pagination.page - 1)
        end = start + pagination.size
        return rows[start:end]
