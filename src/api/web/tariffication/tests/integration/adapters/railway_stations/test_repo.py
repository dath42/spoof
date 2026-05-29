from __future__ import annotations

from collections.abc import Awaitable, Callable

import pytest

from src.api.web.tariffication.adapters.repositories.railway_stations import RailwayStationsForReadAlchemyRepo
from src.api.web.tariffication.application.repo_dto.railway_stations import RailwayStationParentRepoDTO


def _collect_railway_station_ids(parents: list[RailwayStationParentRepoDTO]) -> set[int]:
    ids: set[int] = set()
    for parent in parents:
        ids.add(parent.id)
        ids.update(_collect_railway_station_ids(parent.children))
    return ids


class TestRailwayStationsForReadAlchemyRepo:
    @pytest.mark.asyncio
    async def test_get_railway_station_parents__trees_with_nesting_5_4_and_3__returns_trees_with_correct_id_links(
        self,
        railway_stations_for_read_repo: RailwayStationsForReadAlchemyRepo,
        railway_stations_three_trees_seed,
        assert_railway_station_parent_tree_matches: Callable[
            [RailwayStationParentRepoDTO, tuple[int, list[tuple[int, list]]]],
            None,
        ],
    ) -> None:
        # arrange
        expected_trees = railway_stations_three_trees_seed.expected_trees_by_root_name

        # act
        result = await railway_stations_for_read_repo.get_railway_station_parents()

        # assert
        assert len(result.parents) == 3
        for actual_parent, expected_tree in zip(result.parents, expected_trees, strict=True):
            assert_railway_station_parent_tree_matches(actual_parent, expected_tree)

    @pytest.mark.asyncio
    async def test_get_railway_station_parents__parent_with_nesting_1__returns_correct_id_and_name_mapping(
        self,
        railway_stations_for_read_repo: RailwayStationsForReadAlchemyRepo,
        railway_station_single_parent_nesting_1_seed,
    ) -> None:
        # arrange
        seed = railway_station_single_parent_nesting_1_seed

        # act
        result = await railway_stations_for_read_repo.get_railway_station_parents()

        # assert
        assert len(result.parents) == 1
        parent = result.parents[0]
        assert parent.id == seed.station_id
        assert parent.name == seed.name
        assert parent.children == []

    @pytest.mark.asyncio
    async def test_get_railway_station_parents__archived_stations_in_db__excludes_archived_from_result(
        self,
        railway_stations_for_read_repo: RailwayStationsForReadAlchemyRepo,
        railway_station_test_region_id: int,
        railway_station_insert: Callable[..., Awaitable[int]],
    ) -> None:
        # arrange
        active_root_id = await railway_station_insert(
            name='active-root',
            nested_depth=1,
            region_id=railway_station_test_region_id,
            esr_code='300001',
        )
        archived_root_id = await railway_station_insert(
            name='archived-root',
            nested_depth=1,
            region_id=railway_station_test_region_id,
            esr_code='300002',
            is_archived=True,
        )
        active_child_id = await railway_station_insert(
            name='active-child',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=active_root_id,
            esr_code='300003',
        )
        archived_child_id = await railway_station_insert(
            name='archived-child',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=active_root_id,
            esr_code='300004',
            is_archived=True,
        )

        # act
        result = await railway_stations_for_read_repo.get_railway_station_parents()

        # assert
        assert len(result.parents) == 1
        active_root = result.parents[0]
        assert active_root.id == active_root_id
        assert len(active_root.children) == 1
        assert active_root.children[0].id == active_child_id

        returned_ids = _collect_railway_station_ids(result.parents)
        assert returned_ids == {active_root_id, active_child_id}
        assert archived_root_id not in returned_ids
        assert archived_child_id not in returned_ids
