import datetime as dt

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.suggest_direction_costs.action import SuggestDirectionCostsAction
from src.api.web.tariffication.application.actions.suggest_direction_costs.query import SuggestDirectionCostsQuery
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.dto import PeriodDTO


class TestSuggestDirectionCostsAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = SuggestDirectionCostsAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_execute_query__proper_call__returned_expected(self, create_get_delivery_rate_repo_output_dto):
        # arrange
        period_start = dt.datetime(2026, 1, 1, tzinfo=dt.UTC)
        period_end = dt.datetime(2026, 12, 31, tzinfo=dt.UTC)
        existing_record = create_get_delivery_rate_repo_output_dto(
            period_start_at=period_start,
            period_end_at=period_end,
        )
        self.repo.delivery_rate_details.append(existing_record)
        query = SuggestDirectionCostsQuery(
            period=PeriodDTO(start_at=period_start, end_at=period_end),
        )

        # act
        action_result = await self.action.execute_query(query=query)

        # assert
        assert len(action_result.direction_costs) == 1
        assert action_result.direction_costs[0].region == 'Московская область'
        assert action_result.direction_costs[0].vehicle_types[0].name == '5т тент'

    @pytest.mark.asyncio
    async def test_execute_query__period_not_overlap__returned_empty(self, create_get_delivery_rate_repo_output_dto):
        # arrange
        existing_record = create_get_delivery_rate_repo_output_dto(
            period_start_at=dt.datetime(2027, 1, 1, tzinfo=dt.UTC),
            period_end_at=dt.datetime(2027, 12, 31, tzinfo=dt.UTC),
        )
        self.repo.delivery_rate_details.append(existing_record)
        query = SuggestDirectionCostsQuery(
            period=PeriodDTO(
                start_at=dt.datetime(2026, 1, 1, tzinfo=dt.UTC),
                end_at=dt.datetime(2026, 12, 31, tzinfo=dt.UTC),
            ),
        )

        # act
        action_result = await self.action.execute_query(query=query)

        # assert
        assert action_result.direction_costs == ()

    @pytest.mark.asyncio
    async def test_execute_query__vehicle_type_filter__returned_filtered(
        self,
        create_get_delivery_rate_repo_output_dto,
    ):
        # arrange
        period_start = dt.datetime(2026, 1, 1, tzinfo=dt.UTC)
        period_end = dt.datetime(2026, 12, 31, tzinfo=dt.UTC)
        existing_record = create_get_delivery_rate_repo_output_dto(
            period_start_at=period_start,
            period_end_at=period_end,
        )
        self.repo.delivery_rate_details.append(existing_record)
        query = SuggestDirectionCostsQuery(
            period=PeriodDTO(start_at=period_start, end_at=period_end),
            vehicle_type_id=999,
        )

        # act
        action_result = await self.action.execute_query(query=query)

        # assert
        assert action_result.direction_costs == ()

    @pytest.mark.asyncio
    async def test_execute_query__loading_region_filter__returned_filtered(
        self,
        create_get_delivery_rate_repo_output_dto,
    ):
        # arrange
        period_start = dt.datetime(2026, 1, 1, tzinfo=dt.UTC)
        period_end = dt.datetime(2026, 12, 31, tzinfo=dt.UTC)
        existing_record = create_get_delivery_rate_repo_output_dto(
            period_start_at=period_start,
            period_end_at=period_end,
        )
        self.repo.delivery_rate_details.append(existing_record)
        query = SuggestDirectionCostsQuery(
            period=PeriodDTO(start_at=period_start, end_at=period_end),
            loading_region_ids=(999,),
        )

        # act
        action_result = await self.action.execute_query(query=query)

        # assert
        assert action_result.direction_costs == ()
