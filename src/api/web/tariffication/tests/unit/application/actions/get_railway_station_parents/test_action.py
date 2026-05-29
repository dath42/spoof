from __future__ import annotations

from collections.abc import Callable

import pytest

from src.api.web.tariffication.application.actions.get_railway_station_parents.action import (
    GetRailwayStationParentsAction,
)
from src.api.web.tariffication.application.actions.get_railway_station_parents.query import (
    GetRailwayStationParentsQuery,
)


class TestGetRailwayStationParentsAction:
    @pytest.mark.asyncio
    async def test_execute_query__nested_tree_in_repo__returns_matching_parents_structure(
        self,
        get_railway_station_parents_action: GetRailwayStationParentsAction,
        get_railway_station_parents_query: GetRailwayStationParentsQuery,
        nested_railway_stations_tree_seed,
        assert_railway_station_parent_dto_tree_matches: Callable[..., None],
    ) -> None:
        # arrange
        expected_parents = nested_railway_stations_tree_seed.expected_parents

        # act
        result = await get_railway_station_parents_action.execute_query(get_railway_station_parents_query)

        # assert
        assert len(result.parents) == len(expected_parents)
        for actual_parent, expected_parent in zip(result.parents, expected_parents, strict=True):
            assert_railway_station_parent_dto_tree_matches(actual_parent, expected_parent)

    @pytest.mark.asyncio
    async def test_execute_query__no_stations_in_repo__returns_empty_parents(
        self,
        get_railway_station_parents_action: GetRailwayStationParentsAction,
        get_railway_station_parents_query: GetRailwayStationParentsQuery,
    ) -> None:
        # arrange

        # act
        result = await get_railway_station_parents_action.execute_query(get_railway_station_parents_query)

        # assert
        assert result.parents == []

    @pytest.mark.asyncio
    async def test_execute_query__repo_raises_exception__raises_and_logs_error(
        self,
        get_railway_station_parents_action_with_failing_repo: GetRailwayStationParentsAction,
        get_railway_station_parents_query: GetRailwayStationParentsQuery,
        railway_stations_repo_get_error: RuntimeError,
        recording_logger,
    ) -> None:
        # arrange

        # act
        with pytest.raises(RuntimeError) as exc_info:
            await get_railway_station_parents_action_with_failing_repo.execute_query(
                get_railway_station_parents_query,
            )

        # assert
        assert exc_info.value is railway_stations_repo_get_error
        recording_logger.error.assert_called_once_with(
            'При получении папочной структуры ЖД станций произошла ошибка',
        )

    @pytest.mark.asyncio
    async def test_read__valid_query__returns_matching_parents_structure(
        self,
        get_railway_station_parents_action: GetRailwayStationParentsAction,
        get_railway_station_parents_query: GetRailwayStationParentsQuery,
        nested_railway_stations_tree_seed,
        assert_railway_station_parent_dto_tree_matches: Callable[..., None],
    ) -> None:
        # arrange
        expected_parents = nested_railway_stations_tree_seed.expected_parents

        # act
        result = await get_railway_station_parents_action.read(query=get_railway_station_parents_query)

        # assert
        assert len(result.parents) == len(expected_parents)
        for actual_parent, expected_parent in zip(result.parents, expected_parents, strict=True):
            assert_railway_station_parent_dto_tree_matches(actual_parent, expected_parent)
