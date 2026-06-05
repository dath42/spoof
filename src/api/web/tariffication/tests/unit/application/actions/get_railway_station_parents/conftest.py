from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING
from unittest.mock import MagicMock

import pytest

from src.api.web.tariffication.adapters.repositories.railway_stations import RailwayStationsForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_railway_station_parents.action import (
    GetRailwayStationParentsAction,
)
from src.api.web.tariffication.application.actions.get_railway_station_parents.query import (
    GetRailwayStationParentsQuery,
)
from src.api.web.tariffication.application.actions.get_railway_station_parents.result import (
    RailwayStationParentDTO,
)
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import AbstractLogger, StubLogger


if TYPE_CHECKING:
    ExpectedRailwayStationParentTree = tuple[int, str, list['ExpectedRailwayStationParentTree']]


@dataclass(frozen=True)
class NestedRailwayStationsTreeSeed:
    expected_parents: tuple[ExpectedRailwayStationParentTree, ...]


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
def get_railway_station_parents_query() -> GetRailwayStationParentsQuery:
    return GetRailwayStationParentsQuery()


@pytest.fixture
def get_railway_station_parents_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    railway_stations_for_read_in_memory_repo: RailwayStationsForReadInMemoryRepo,
) -> GetRailwayStationParentsAction:
    return GetRailwayStationParentsAction(
        uow=in_memory_uow,
        logger=stub_logger,
        repo=railway_stations_for_read_in_memory_repo,
    )


@pytest.fixture
def nested_railway_stations_tree_seed(
    railway_stations_for_read_in_memory_repo: RailwayStationsForReadInMemoryRepo,
) -> NestedRailwayStationsTreeSeed:
    repo = railway_stations_for_read_in_memory_repo

    root_alpha_id = repo.add_station(name='root-alpha')
    alpha_child_first_id = repo.add_station(name='alpha-child-first', railway_station_id=root_alpha_id)
    alpha_grandchild_id = repo.add_station(name='alpha-grandchild', railway_station_id=alpha_child_first_id)
    alpha_child_second_id = repo.add_station(name='alpha-child-second', railway_station_id=root_alpha_id)
    root_beta_id = repo.add_station(name='root-beta')

    return NestedRailwayStationsTreeSeed(
        expected_parents=(
            (
                root_alpha_id,
                'root-alpha',
                [
                    (
                        alpha_child_first_id,
                        'alpha-child-first',
                        [(alpha_grandchild_id, 'alpha-grandchild', [])],
                    ),
                    (alpha_child_second_id, 'alpha-child-second', []),
                ],
            ),
            (root_beta_id, 'root-beta', []),
        ),
    )


@pytest.fixture
def railway_stations_repo_get_error() -> RuntimeError:
    return RuntimeError('services failure')


@pytest.fixture
def railway_stations_for_read_in_memory_repo_with_get_error(
    railway_stations_for_read_in_memory_repo: RailwayStationsForReadInMemoryRepo,
    railway_stations_repo_get_error: RuntimeError,
) -> RailwayStationsForReadInMemoryRepo:
    railway_stations_for_read_in_memory_repo.configure_get_error(railway_stations_repo_get_error)
    return railway_stations_for_read_in_memory_repo


@pytest.fixture
def get_railway_station_parents_action_with_failing_repo(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    recording_logger: MagicMock,
    railway_stations_for_read_in_memory_repo_with_get_error: RailwayStationsForReadInMemoryRepo,
) -> GetRailwayStationParentsAction:
    return GetRailwayStationParentsAction(
        uow=in_memory_uow,
        logger=recording_logger,
        repo=railway_stations_for_read_in_memory_repo_with_get_error,
    )


@pytest.fixture
def assert_railway_station_parent_dto_tree_matches() -> Callable[
    [RailwayStationParentDTO, ExpectedRailwayStationParentTree],
    None,
]:
    def _assert(node: RailwayStationParentDTO, expected: ExpectedRailwayStationParentTree) -> None:
        expected_id, expected_name, expected_children = expected
        assert node.id == expected_id
        assert node.name == expected_name
        assert len(node.children) == len(expected_children)
        for child_node, child_expected in zip(node.children, expected_children, strict=True):
            _assert(child_node, child_expected)

    return _assert
