from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from unittest.mock import MagicMock

import pytest

from src.api.web.tariffication.adapters.repositories.railway_stations import RailwayStationsForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_railway_stations.query import GetRailwayStationsQuery
from src.api.web.tariffication.application.actions.get_railway_stations.sorting_enum import (
    GetRailwayStationsSortingEnum,
)
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import AbstractLogger, StubLogger
from src.shared_kernel.application.pagination import PageSizePagination


@dataclass(frozen=True)
class RailwayStationsListSeed:
    parent_id: int
    first_station_id: int
    first_station_name: str
    first_station_esr_code: str
    second_station_id: int
    second_station_name: str
    second_station_esr_code: str


@pytest.fixture
def railway_stations_for_read_in_memory_repo() -> RailwayStationsForReadInMemoryRepo:
    return RailwayStationsForReadInMemoryRepo()


@pytest.fixture
def in_memory_uow() -> AsyncInMemoryUnitOfWork:
    return AsyncInMemoryUnitOfWork()


@pytest.fixture
def stub_logger() -> StubLogger:
    return StubLogger()


@pytest.fixture
def recording_logger() -> MagicMock:
    return MagicMock(spec=AbstractLogger)


@pytest.fixture
def get_railway_stations_query() -> Callable[..., GetRailwayStationsQuery]:
    def _factory(
        *,
        parent_id: int | None = None,
        search_str: str | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: list[GetRailwayStationsSortingEnum] | None = None,
    ) -> GetRailwayStationsQuery:
        return GetRailwayStationsQuery(
            parent_id=parent_id,
            search_str=search_str,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=tuple(sort_fields) if sort_fields else None,
        )

    return _factory


@pytest.fixture
def railway_stations_list_seed(
    railway_stations_for_read_in_memory_repo: RailwayStationsForReadInMemoryRepo,
) -> RailwayStationsListSeed:
    parent_id = railway_stations_for_read_in_memory_repo.add_station(name='stations-parent', esr_code='510001')
    first_station_id = railway_stations_for_read_in_memory_repo.add_station(
        name='station-first',
        esr_code='510002',
        railway_station_id=parent_id,
    )
    second_station_id = railway_stations_for_read_in_memory_repo.add_station(
        name='station-second',
        esr_code='510003',
        railway_station_id=parent_id,
    )
    return RailwayStationsListSeed(
        parent_id=parent_id,
        first_station_id=first_station_id,
        first_station_name='station-first',
        first_station_esr_code='510002',
        second_station_id=second_station_id,
        second_station_name='station-second',
        second_station_esr_code='510003',
    )


@pytest.fixture
def railway_stations_repo_get_error() -> RuntimeError:
    return RuntimeError('repo failure')


@pytest.fixture
def railway_stations_for_read_in_memory_repo_with_get_error(
    railway_stations_for_read_in_memory_repo: RailwayStationsForReadInMemoryRepo,
    railway_stations_repo_get_error: RuntimeError,
) -> RailwayStationsForReadInMemoryRepo:
    railway_stations_for_read_in_memory_repo.configure_get_error(railway_stations_repo_get_error)
    return railway_stations_for_read_in_memory_repo
