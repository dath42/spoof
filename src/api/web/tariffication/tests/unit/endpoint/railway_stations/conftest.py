from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


if TYPE_CHECKING:
    ExpectedRailwayStationParentTree = tuple[int, str, list['ExpectedRailwayStationParentTree']]


@dataclass(frozen=True)
class NestedRailwayStationsTreeSeed:
    expected_parents: tuple[ExpectedRailwayStationParentTree, ...]


@dataclass(frozen=True)
class RailwayStationsFlatSeed:
    parent_id: int
    first_station_id: int
    first_station_name: str
    first_station_esr_code: str
    second_station_id: int
    second_station_name: str
    second_station_esr_code: str


@pytest.fixture
def get_railway_station_parents_url() -> str:
    return '/web/v1/tariffication/railway-stations/parents'


@pytest.fixture
def nested_railway_stations_tree_seed(
    tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
) -> NestedRailwayStationsTreeSeed:
    repo = tariffication_for_read_repo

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
def railway_stations_flat_seed(
    tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
) -> RailwayStationsFlatSeed:
    parent_id = tariffication_for_read_repo.add_station(name='stations-parent', esr_code='610001')
    first_station_id = tariffication_for_read_repo.add_station(
        name='station-first',
        esr_code='610002',
        railway_station_id=parent_id,
    )
    second_station_id = tariffication_for_read_repo.add_station(
        name='station-second',
        esr_code='610003',
        railway_station_id=parent_id,
    )
    return RailwayStationsFlatSeed(
        parent_id=parent_id,
        first_station_id=first_station_id,
        first_station_name='station-first',
        first_station_esr_code='610002',
        second_station_id=second_station_id,
        second_station_name='station-second',
        second_station_esr_code='610003',
    )


@pytest.fixture
def railway_stations_repo_get_error() -> RuntimeError:
    return RuntimeError('services failure')


@pytest.fixture
def configure_tariffication_for_read_repo_get_error(
    tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
    railway_stations_repo_get_error: RuntimeError,
) -> RuntimeError:
    tariffication_for_read_repo.configure_get_error(railway_stations_repo_get_error)
    return railway_stations_repo_get_error


@pytest.fixture
def assert_parents_json_tree_matches() -> Callable[[dict[str, Any], ExpectedRailwayStationParentTree], None]:
    def _assert(node: dict[str, Any], expected: ExpectedRailwayStationParentTree) -> None:
        expected_id, expected_name, expected_children = expected
        assert node['ID'] == expected_id
        assert node['name'] == expected_name
        assert len(node['children']) == len(expected_children)
        for child_node, child_expected in zip(node['children'], expected_children, strict=True):
            _assert(child_node, child_expected)

    return _assert


@pytest.fixture
def assert_railway_station_json_matches() -> Callable[[dict[str, Any], tuple[int, str, str]], None]:
    def _assert(station: dict[str, Any], expected: tuple[int, str, str]) -> None:
        expected_id, expected_name, expected_esr_code = expected
        assert station['ID'] == expected_id
        assert station['name'] == expected_name
        assert station['esrCode'] == expected_esr_code

    return _assert


@pytest.fixture
def configure_tariffication_repo_get_error(
    tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
    railway_stations_repo_get_error: RuntimeError,
) -> RuntimeError:
    tariffication_for_read_repo.configure_get_error(railway_stations_repo_get_error)
    return railway_stations_repo_get_error
