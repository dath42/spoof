import datetime as dt
from decimal import Decimal

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.domain.enums import VATEnum
from src.tariffication.domain.enums import RegionTypesEnum


class TestTarifficationForReadAlchemyRepoSuggestDirectionCosts:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadAlchemyRepo(
            session_manager=AsyncAlchemySessionManager(),
        )

    @pytest.mark.asyncio
    async def test_suggest_direction_costs__proper_call__return_expected(
        self,
        create_delivery_rate,
        create_region,
        create_railway_station,
        create_vehicle_type,
        create_product_group,
        create_direction_cost,
        db_session_in_active_transaction,
        suggest_direction_costs_repo_input,
        assert_num_queries,
    ):
        # arrange
        period_start = dt.datetime(2026, 1, 1, tzinfo=dt.UTC)
        period_end = dt.datetime(2026, 12, 31, tzinfo=dt.UTC)
        region_for_region_name = await create_region(name='Московская область', region_type=RegionTypesEnum.REGION)
        region_city = await create_region(
            name='Рязань',
            region_type=RegionTypesEnum.CITY,
            parent=region_for_region_name,
        )
        railway_station = await create_railway_station(name='Станция Рязань', region=region_city)
        loading_region = await create_region(
            name='Москва',
            region_type=RegionTypesEnum.CITY,
            parent=region_for_region_name,
        )
        delivery_rate = await create_delivery_rate(
            loading_region=loading_region,
            loading_railway_station=railway_station,
            period_start_at=period_start,
            period_end_at=period_end,
        )
        vehicle_type = await create_vehicle_type(name='5т тент')
        product_group = await create_product_group(name='XPS')
        other_vehicle_type = await create_vehicle_type(name='10т тент')
        matched_direction_cost = await create_direction_cost(
            delivery_rate=delivery_rate,
            vehicle_type=vehicle_type,
            railway_station=railway_station,
            product_groups=[product_group],
        )
        await create_direction_cost(
            delivery_rate=delivery_rate,
            vehicle_type=other_vehicle_type,
            region=region_city,
            product_groups=[product_group],
            customer_delivery_cost=Decimal('100.00'),
        )
        other_delivery_rate = await create_delivery_rate(
            loading_region=loading_region,
            period_start_at=dt.datetime(2027, 1, 1, tzinfo=dt.UTC),
            period_end_at=dt.datetime(2027, 12, 31, tzinfo=dt.UTC),
        )
        await create_direction_cost(
            delivery_rate=other_delivery_rate,
            vehicle_type=vehicle_type,
            region=region_city,
            product_groups=[product_group],
        )

        # act
        async with assert_num_queries(5):
            repo_result = await self.repo.suggest_direction_costs(
                repo_input=suggest_direction_costs_repo_input(
                    period_start_at=period_start,
                    period_end_at=period_end,
                    loading_region_ids=(loading_region.id,),
                    vehicle_type_id=vehicle_type.id,
                    product_group_id=product_group.id,
                ),
            )

        # assert
        assert len(repo_result.direction_costs) == 1
        assert repo_result.direction_costs[0].id == matched_direction_cost.id
        assert repo_result.direction_costs[0].region == 'Московская область'
        assert repo_result.direction_costs[0].loading_place.name == 'Станция Рязань'
        assert repo_result.direction_costs[0].loading_place.type == LoadingPlaceTypesEnum.RAILWAY_STATION
        assert repo_result.direction_costs[0].vehicle_types[0].name == '5т тент'
        assert repo_result.direction_costs[0].product_groups[0].name == 'XPS'
        assert repo_result.direction_costs[0].vat == VATEnum.VAT_TWENTY_TWO

    @pytest.mark.asyncio
    async def test_suggest_direction_costs__period_not_overlap__returned_empty(
        self,
        create_delivery_rate,
        create_region,
        create_vehicle_type,
        create_direction_cost,
        db_session_in_active_transaction,
        suggest_direction_costs_repo_input,
        assert_num_queries,
    ):
        # arrange
        loading_region = await create_region(name='Москва', region_type=RegionTypesEnum.CITY)
        delivery_rate = await create_delivery_rate(
            loading_region=loading_region,
            period_start_at=dt.datetime(2027, 1, 1, tzinfo=dt.UTC),
            period_end_at=dt.datetime(2027, 12, 31, tzinfo=dt.UTC),
        )
        vehicle_type = await create_vehicle_type()
        await create_direction_cost(
            delivery_rate=delivery_rate,
            vehicle_type=vehicle_type,
            region=loading_region,
        )

        # act
        async with assert_num_queries(1):
            repo_result = await self.repo.suggest_direction_costs(
                repo_input=suggest_direction_costs_repo_input(
                    period_start_at=dt.datetime(2026, 1, 1, tzinfo=dt.UTC),
                    period_end_at=dt.datetime(2026, 12, 31, tzinfo=dt.UTC),
                ),
            )

        # assert
        assert repo_result.direction_costs == ()
