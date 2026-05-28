from __future__ import annotations

from collections.abc import Callable

import pytest

from src.api.web.tariffication.adapters.repositories.railway_stations import RailwayStationsForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_railway_stations.action import GetRailwayStationsAction
from src.api.web.tariffication.application.actions.get_railway_stations.query import GetRailwayStationsQuery
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger


class TestGetRailwayStationsAction:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        in_memory_uow: AsyncInMemoryUnitOfWork,
        stub_logger: StubLogger,
        railway_stations_for_read_in_memory_repo: RailwayStationsForReadInMemoryRepo,
    ):
        self.action = GetRailwayStationsAction(
            uow=in_memory_uow,
            logger=stub_logger,
            repo=railway_stations_for_read_in_memory_repo,
        )

    @pytest.mark.asyncio
    async def test_execute_query__stations_exist_for_parent__returns_result_with_correct_mapping(
        self,
        railway_stations_list_seed,
        get_railway_stations_query: Callable[..., GetRailwayStationsQuery],
    ) -> None:
        # arrange
        seed = railway_stations_list_seed
        query = get_railway_stations_query(parent_id=seed.parent_id)

        # act
        result = await self.action.execute_query(query)

        # assert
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
    async def test_execute_query__search_str_matches_name_or_esr_code__returns_only_filtered_stations(
        self,
        railway_stations_for_read_in_memory_repo,
        get_railway_stations_query: Callable[..., GetRailwayStationsQuery],
    ) -> None:
        # arrange
        parent_id = railway_stations_for_read_in_memory_repo.add_station(name='search-parent', esr_code='520001')
        station_by_name_id = railway_stations_for_read_in_memory_repo.add_station(
            name='north terminal',
            esr_code='520002',
            railway_station_id=parent_id,
        )
        station_by_esr_id = railway_stations_for_read_in_memory_repo.add_station(
            name='south terminal',
            esr_code='888123',
            railway_station_id=parent_id,
        )
        railway_stations_for_read_in_memory_repo.add_station(
            name='west station',
            esr_code='520004',
            railway_station_id=parent_id,
        )

        # act
        result_by_name = await self.action.execute_query(
            get_railway_stations_query(parent_id=parent_id, search_str='north'),
        )
        result_by_esr = await self.action.execute_query(
            get_railway_stations_query(parent_id=parent_id, search_str='123'),
        )

        # assert
        assert [station.id for station in result_by_name.railway_stations] == [station_by_name_id]
        assert [station.id for station in result_by_esr.railway_stations] == [station_by_esr_id]

    @pytest.mark.asyncio
    async def test_execute_query__archived_station_exists_for_parent__returns_only_non_archived_stations(
        self,
        railway_stations_for_read_in_memory_repo,
        get_railway_stations_query: Callable[..., GetRailwayStationsQuery],
    ) -> None:
        # arrange
        parent_id = railway_stations_for_read_in_memory_repo.add_station(name='archived-parent', esr_code='530001')
        active_station_id = railway_stations_for_read_in_memory_repo.add_station(
            name='active-station',
            esr_code='530002',
            railway_station_id=parent_id,
        )
        archived_station_id = railway_stations_for_read_in_memory_repo.add_station(
            name='archived-station',
            esr_code='530003',
            railway_station_id=parent_id,
            is_archived=True,
        )

        # act
        result = await self.action.execute_query(
            get_railway_stations_query(parent_id=parent_id),
        )

        # assert
        returned_ids = [station.id for station in result.railway_stations]
        assert returned_ids == [active_station_id]
        assert archived_station_id not in returned_ids

    @pytest.mark.asyncio
    async def test_execute_query__repo_raises_exception__raises_and_logs_error(
        self,
        in_memory_uow: AsyncInMemoryUnitOfWork,
        railway_stations_for_read_in_memory_repo_with_get_error: RailwayStationsForReadInMemoryRepo,
        get_railway_stations_query: Callable[..., GetRailwayStationsQuery],
        railway_stations_repo_get_error: RuntimeError,
        recording_logger,
    ) -> None:
        # arrange
        action = GetRailwayStationsAction(
            uow=in_memory_uow,
            logger=recording_logger,
            repo=railway_stations_for_read_in_memory_repo_with_get_error,
        )

        # act
        with pytest.raises(RuntimeError) as exc_info:
            await action.execute_query(get_railway_stations_query())

        # assert
        assert exc_info.value is railway_stations_repo_get_error
        recording_logger.error.assert_called_once_with('При получении списка ЖД станций произошла ошибка')

    @pytest.mark.asyncio
    async def test_read__valid_query__returns_result_with_correct_mapping(
        self,
        railway_stations_list_seed,
        get_railway_stations_query: Callable[..., GetRailwayStationsQuery],
    ) -> None:
        # arrange
        seed = railway_stations_list_seed
        query = get_railway_stations_query(parent_id=seed.parent_id)

        # act
        result = await self.action.read(query=query)

        # assert
        assert len(result.railway_stations) == 2
        assert result.railway_stations[0].id == seed.first_station_id
        assert result.railway_stations[1].id == seed.second_station_id
