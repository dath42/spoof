from __future__ import annotations

from collections.abc import Awaitable, Callable

import pytest

from src.api.web.tariffication.adapters.repositories.railway_stations import RailwayStationsForReadAlchemyRepo
from src.api.web.tariffication.application.actions.get_railway_stations.sorting_enum import (
    GetRailwayStationsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.railway_stations import (
    GetRailwayStationsRepoInput,
    RailwayStationParentRepoDTO,
)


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
        collect_railway_station_ids: Callable[..., set[int]],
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

        returned_ids = collect_railway_station_ids(result.parents)
        assert returned_ids == {active_root_id, active_child_id}
        assert archived_root_id not in returned_ids
        assert archived_child_id not in returned_ids

    @pytest.mark.asyncio
    async def test_get_railway_stations__stations_exist_for_parent__returns_correct_mapping_from_db(
        self,
        railway_stations_for_read_repo: RailwayStationsForReadAlchemyRepo,
        railway_stations_list_seed,
        get_railway_stations_repo_input: Callable[..., GetRailwayStationsRepoInput],
    ) -> None:
        # arrange
        seed = railway_stations_list_seed

        # act
        result = await railway_stations_for_read_repo.get_railway_stations(
            dto=get_railway_stations_repo_input(parent_id=seed.parent_id),
        )

        # assert
        assert result.total_count == 2
        assert len(result.railway_stations) == 2
        first_station = result.railway_stations[0]
        second_station = result.railway_stations[1]
        assert first_station.id == seed.first_station_id
        assert first_station.name == seed.first_station_name
        assert first_station.esr_code == seed.first_station_esr_code
        assert second_station.id == seed.second_station_id
        assert second_station.name == seed.second_station_name
        assert second_station.esr_code == seed.second_station_esr_code

    @pytest.mark.asyncio
    async def test_get_railway_stations__search_str_matches_name_or_esr_code__returns_filtered_stations(
        self,
        railway_stations_for_read_repo: RailwayStationsForReadAlchemyRepo,
        railway_station_test_region_id: int,
        railway_station_insert: Callable[..., Awaitable[int]],
        get_railway_stations_repo_input: Callable[..., GetRailwayStationsRepoInput],
    ) -> None:
        # arrange
        parent_id = await railway_station_insert(
            name='search-parent',
            nested_depth=1,
            region_id=railway_station_test_region_id,
            esr_code='420001',
        )
        station_by_name_id = await railway_station_insert(
            name='north terminal',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='420002',
        )
        station_by_esr_id = await railway_station_insert(
            name='south terminal',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='555999',
        )
        await railway_station_insert(
            name='west station',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='420004',
        )

        # act
        result_by_name = await railway_stations_for_read_repo.get_railway_stations(
            dto=get_railway_stations_repo_input(parent_id=parent_id, search_str='north'),
        )
        result_by_esr = await railway_stations_for_read_repo.get_railway_stations(
            dto=get_railway_stations_repo_input(parent_id=parent_id, search_str='599'),
        )

        # assert
        assert result_by_name.total_count == 1
        assert [station.id for station in result_by_name.railway_stations] == [station_by_name_id]
        assert result_by_esr.total_count == 1
        assert [station.id for station in result_by_esr.railway_stations] == [station_by_esr_id]

    @pytest.mark.asyncio
    async def test_get_railway_stations__archived_stations_in_db__never_returns_archived_stations(
        self,
        railway_stations_for_read_repo: RailwayStationsForReadAlchemyRepo,
        railway_station_test_region_id: int,
        railway_station_insert: Callable[..., Awaitable[int]],
        get_railway_stations_repo_input: Callable[..., GetRailwayStationsRepoInput],
    ) -> None:
        # arrange
        parent_id = await railway_station_insert(
            name='archived-parent',
            nested_depth=1,
            region_id=railway_station_test_region_id,
            esr_code='430001',
        )
        active_station_id = await railway_station_insert(
            name='active-station',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='430002',
        )
        archived_station_id = await railway_station_insert(
            name='archived-station',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='430003',
            is_archived=True,
        )

        # act
        result = await railway_stations_for_read_repo.get_railway_stations(
            dto=get_railway_stations_repo_input(parent_id=parent_id),
        )

        # assert
        assert result.total_count == 1
        returned_ids = [station.id for station in result.railway_stations]
        assert returned_ids == [active_station_id]
        assert archived_station_id not in returned_ids

    @pytest.mark.asyncio
    async def test_get_railway_stations__pagination__return_expected_page(
        self,
        railway_stations_for_read_repo: RailwayStationsForReadAlchemyRepo,
        railway_station_test_region_id: int,
        railway_station_insert: Callable[..., Awaitable[int]],
        get_railway_stations_repo_input: Callable[..., GetRailwayStationsRepoInput],
    ) -> None:
        # arrange
        parent_id = await railway_station_insert(
            name='pagination-parent',
            nested_depth=1,
            region_id=railway_station_test_region_id,
            esr_code='440001',
        )
        await railway_station_insert(
            name='А',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='440002',
        )
        await railway_station_insert(
            name='Б',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='440003',
        )
        await railway_station_insert(
            name='В',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='440004',
        )

        # act
        result = await railway_stations_for_read_repo.get_railway_stations(
            dto=get_railway_stations_repo_input(parent_id=parent_id, page=2, size=2),
        )

        # assert
        assert result.total_count == 3
        assert len(result.railway_stations) == 1
        assert result.railway_stations[0].name == 'В'

    @pytest.mark.asyncio
    async def test_get_railway_stations__sort_by_name_desc__return_stations_in_expected_order(
        self,
        railway_stations_for_read_repo: RailwayStationsForReadAlchemyRepo,
        railway_station_test_region_id: int,
        railway_station_insert: Callable[..., Awaitable[int]],
        get_railway_stations_repo_input: Callable[..., GetRailwayStationsRepoInput],
    ) -> None:
        # arrange
        parent_id = await railway_station_insert(
            name='sort-parent',
            nested_depth=1,
            region_id=railway_station_test_region_id,
            esr_code='450001',
        )
        await railway_station_insert(
            name='А',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='450002',
        )
        await railway_station_insert(
            name='Я',
            nested_depth=2,
            region_id=railway_station_test_region_id,
            railway_station_id=parent_id,
            esr_code='450003',
        )

        # act
        result = await railway_stations_for_read_repo.get_railway_stations(
            dto=get_railway_stations_repo_input(
                parent_id=parent_id,
                sort_fields=[GetRailwayStationsSortingEnum.NAME_DESC],
            ),
        )

        # assert
        assert result.total_count == 2
        assert result.railway_stations[0].name == 'Я'
        assert result.railway_stations[1].name == 'А'
