from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.web.tariffication.adapters.repositories.railway_stations import RailwayStationsForReadAlchemyRepo
from src.api.web.tariffication.application.actions.get_railway_stations.sorting_enum import (
    GetRailwayStationsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.railway_stations import (
    GetRailwayStationsRepoInput,
    RailwayStationParentRepoDTO,
)
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import RailwayStation, Region


if TYPE_CHECKING:
    ExpectedRailwayStationTree = tuple[int, list['ExpectedRailwayStationTree']]


RAILWAY_STATION_TEST_REGION_NAME = 'pytest.railway_stations.region'
RAILWAY_STATION_TEST_REGION_LATITUDE = '55.7558000'
RAILWAY_STATION_TEST_REGION_LONGITUDE = '37.6173000'


@dataclass(frozen=True)
class RailwayStationTreeSeed:
    root_name: str
    nesting_depth: int
    chain_ids: tuple[int, ...]


@dataclass(frozen=True)
class RailwayStationsThreeTreesSeed:
    tree_depth_5: RailwayStationTreeSeed
    tree_depth_4: RailwayStationTreeSeed
    tree_depth_3: RailwayStationTreeSeed

    @property
    def expected_trees_by_root_name(self) -> tuple[ExpectedRailwayStationTree, ...]:
        return (
            self._to_expected_tree(self.tree_depth_5),
            self._to_expected_tree(self.tree_depth_4),
            self._to_expected_tree(self.tree_depth_3),
        )

    @staticmethod
    def _to_expected_tree(seed: RailwayStationTreeSeed) -> ExpectedRailwayStationTree:
        chain_ids = list(seed.chain_ids)
        node: ExpectedRailwayStationTree = (chain_ids.pop(), [])
        for station_id in reversed(chain_ids):
            node = (station_id, [node])
        return node


@dataclass(frozen=True)
class RailwayStationSingleParentSeed:
    station_id: int
    name: str


@dataclass(frozen=True)
class RailwayStationsListSeed:
    parent_id: int | None
    first_station_id: int
    first_station_name: str
    first_station_esr_code: str
    second_station_id: int
    second_station_name: str
    second_station_esr_code: str


@pytest.fixture
def get_railway_stations_repo_input() -> Callable[..., GetRailwayStationsRepoInput]:
    def _factory(
        *,
        parent_id: int | None,
        search_str: str | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: list[GetRailwayStationsSortingEnum] | None = None,
    ) -> GetRailwayStationsRepoInput:
        return GetRailwayStationsRepoInput(
            parent_id=parent_id,
            search_str=search_str,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=sort_fields,
        )

    return _factory


@pytest.fixture
def railway_stations_for_read_repo(
    db_session_in_active_transaction: AsyncSession,
) -> RailwayStationsForReadAlchemyRepo:
    return RailwayStationsForReadAlchemyRepo(session_manager=AsyncAlchemySessionManager())


@pytest.fixture
async def railway_station_test_region_id(
    db_session_in_active_transaction: AsyncSession,
) -> int:
    region = Region(
        name=RAILWAY_STATION_TEST_REGION_NAME,
        nested_depth=1,
        region_id=None,
        latitude=RAILWAY_STATION_TEST_REGION_LATITUDE,
        longitude=RAILWAY_STATION_TEST_REGION_LONGITUDE,
        guid=uuid.uuid4(),
        is_archived=False,
    )
    db_session_in_active_transaction.add(region)
    await db_session_in_active_transaction.flush()
    return region.id


@pytest.fixture
def railway_station_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        name: str,
        nested_depth: int,
        region_id: int,
        railway_station_id: int | None = None,
        esr_code: str | None = None,
        is_archived: bool = False,
    ) -> int:
        row = RailwayStation(
            name=name,
            nested_depth=nested_depth,
            esr_code=esr_code or f'{nested_depth:06d}'[:6],
            railway_station_id=railway_station_id,
            region_id=region_id,
            is_archived=is_archived,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def railway_station_insert_chain(
    railway_station_insert: Callable[..., Awaitable[int]],
) -> Callable[..., Awaitable[tuple[int, ...]]]:
    async def _insert_chain(
        *,
        root_name: str,
        nesting_depth: int,
        region_id: int,
    ) -> tuple[int, ...]:
        chain_ids: list[int] = []
        parent_id: int | None = None
        for level in range(1, nesting_depth + 1):
            station_id = await railway_station_insert(
                name=f'{root_name}-level-{level}',
                nested_depth=level,
                region_id=region_id,
                railway_station_id=parent_id,
            )
            chain_ids.append(station_id)
            parent_id = station_id
        return tuple(chain_ids)

    return _insert_chain


@pytest.fixture
async def railway_stations_three_trees_seed(
    railway_station_test_region_id: int,
    railway_station_insert_chain: Callable[..., Awaitable[tuple[int, ...]]],
) -> RailwayStationsThreeTreesSeed:
    tree_depth_5_ids = await railway_station_insert_chain(
        root_name='tree-alpha-depth-5',
        nesting_depth=5,
        region_id=railway_station_test_region_id,
    )
    tree_depth_4_ids = await railway_station_insert_chain(
        root_name='tree-beta-depth-4',
        nesting_depth=4,
        region_id=railway_station_test_region_id,
    )
    tree_depth_3_ids = await railway_station_insert_chain(
        root_name='tree-gamma-depth-3',
        nesting_depth=3,
        region_id=railway_station_test_region_id,
    )
    return RailwayStationsThreeTreesSeed(
        tree_depth_5=RailwayStationTreeSeed(
            root_name='tree-alpha-depth-5',
            nesting_depth=5,
            chain_ids=tree_depth_5_ids,
        ),
        tree_depth_4=RailwayStationTreeSeed(
            root_name='tree-beta-depth-4',
            nesting_depth=4,
            chain_ids=tree_depth_4_ids,
        ),
        tree_depth_3=RailwayStationTreeSeed(
            root_name='tree-gamma-depth-3',
            nesting_depth=3,
            chain_ids=tree_depth_3_ids,
        ),
    )


@pytest.fixture
async def railway_station_single_parent_nesting_1_seed(
    railway_station_test_region_id: int,
    railway_station_insert: Callable[..., Awaitable[int]],
) -> RailwayStationSingleParentSeed:
    name = 'railway-station-parent-nesting-1'
    station_id = await railway_station_insert(
        name=name,
        nested_depth=1,
        region_id=railway_station_test_region_id,
        esr_code='100001',
    )
    return RailwayStationSingleParentSeed(station_id=station_id, name=name)


@pytest.fixture
def assert_railway_station_parent_tree_matches() -> Callable[
    [RailwayStationParentRepoDTO, ExpectedRailwayStationTree],
    None,
]:
    def _assert(node: RailwayStationParentRepoDTO, expected: ExpectedRailwayStationTree) -> None:
        expected_id, expected_children = expected
        assert node.id == expected_id
        assert len(node.children) == len(expected_children)
        for child_node, child_expected in zip(node.children, expected_children, strict=True):
            _assert(child_node, child_expected)

    return _assert


@pytest.fixture
def collect_railway_station_ids() -> Callable[[list[RailwayStationParentRepoDTO]], set[int]]:
    def _collect(parents: list[RailwayStationParentRepoDTO]) -> set[int]:
        ids: set[int] = set()
        for parent in parents:
            ids.add(parent.id)
            ids.update(_collect(parent.children))
        return ids

    return _collect


@pytest.fixture
async def railway_stations_list_seed(
    railway_station_test_region_id: int,
    railway_station_insert: Callable[..., Awaitable[int]],
) -> RailwayStationsListSeed:
    parent_id = await railway_station_insert(
        name='stations-parent',
        nested_depth=1,
        region_id=railway_station_test_region_id,
        esr_code='410001',
    )
    first_station_id = await railway_station_insert(
        name='station-first',
        nested_depth=2,
        region_id=railway_station_test_region_id,
        railway_station_id=parent_id,
        esr_code='410002',
    )
    second_station_id = await railway_station_insert(
        name='station-second',
        nested_depth=2,
        region_id=railway_station_test_region_id,
        railway_station_id=parent_id,
        esr_code='410003',
    )
    return RailwayStationsListSeed(
        parent_id=parent_id,
        first_station_id=first_station_id,
        first_station_name='station-first',
        first_station_esr_code='410002',
        second_station_id=second_station_id,
        second_station_name='station-second',
        second_station_esr_code='410003',
    )
