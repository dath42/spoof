from decimal import Decimal

import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.domain.enums import VATEnum
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.domain.enums import RegionTypesEnum


class TestTarifficationForReadAlchemyRepoGetDeliveryRate:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadAlchemyRepo(
            session_manager=AsyncAlchemySessionManager(),
        )

    @pytest.mark.asyncio
    async def test_get_delivery_rate__proper_call__return_expected(
        self,
        create_delivery_rate,
        create_region,
        create_railway_station,
        create_vehicle_type,
        create_product_group,
        create_direction_cost,
        db_session_in_active_transaction,
        get_delivery_rate_repo_input,
        assert_num_queries,
    ):
        # arrange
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
            comment='Детальный тариф',
        )
        vehicle_type = await create_vehicle_type(name='5т тент')
        product_group = await create_product_group(name='XPS')
        await create_direction_cost(
            delivery_rate=delivery_rate,
            vehicle_type=vehicle_type,
            railway_station=railway_station,
            product_groups=[product_group],
        )
        await create_direction_cost(
            delivery_rate=delivery_rate,
            vehicle_type=vehicle_type,
            region=region_city,
            product_groups=[product_group],
            customer_delivery_cost=Decimal('100.00'),
        )

        # act
        async with assert_num_queries(7):
            repo_result = await self.repo.get_delivery_rate(
                repo_input=get_delivery_rate_repo_input(id=delivery_rate.id),
            )

        # assert
        assert repo_result.id == delivery_rate.id
        assert repo_result.comment == 'Детальный тариф'
        assert repo_result.is_sum_with_vat is True
        assert repo_result.is_time_in_hours is True
        assert repo_result.responsible_person.full_name == 'Иванов Иван'
        assert repo_result.responsible_person.division == 'Склад Техно'
        assert len(repo_result.loading_places) == 2
        assert repo_result.loading_places[0].name == 'Москва'
        assert repo_result.loading_places[0].type == LoadingPlaceTypesEnum.REGION
        assert repo_result.loading_places[1].name == 'Станция Рязань'
        assert repo_result.loading_places[1].type == LoadingPlaceTypesEnum.RAILWAY_STATION
        assert len(repo_result.direction_costs) == 2
        assert repo_result.direction_costs[0].id < repo_result.direction_costs[1].id
        railway_direction_cost = repo_result.direction_costs[0]
        region_direction_cost = repo_result.direction_costs[1]
        assert region_direction_cost.region == 'Московская область'
        assert railway_direction_cost.region == 'Московская область'
        assert region_direction_cost.loading_place.name == 'Рязань'
        assert railway_direction_cost.loading_place.name == 'Станция Рязань'
        assert region_direction_cost.vehicle_types[0].name == '5т тент'
        assert region_direction_cost.product_groups[0].name == 'XPS'
        assert region_direction_cost.vat == VATEnum.VAT_TWENTY_TWO
        assert region_direction_cost.customer_delivery_cost == Decimal('100.00')

    @pytest.mark.asyncio
    async def test_get_delivery_rate__region_without_parent_region__return_empty_region_name(
        self,
        create_delivery_rate,
        create_region,
        create_vehicle_type,
        create_direction_cost,
        db_session_in_active_transaction,
        get_delivery_rate_repo_input,
        assert_num_queries,
    ):
        # arrange
        region_country = await create_region(name='Страна', region_type=RegionTypesEnum.COUNTRY)
        delivery_rate = await create_delivery_rate()
        vehicle_type = await create_vehicle_type()
        await create_direction_cost(
            delivery_rate=delivery_rate,
            vehicle_type=vehicle_type,
            region=region_country,
        )

        # act
        async with assert_num_queries(6):
            repo_result = await self.repo.get_delivery_rate(
                repo_input=get_delivery_rate_repo_input(id=delivery_rate.id),
            )

        # assert
        assert repo_result.direction_costs[0].region == ''

    @pytest.mark.asyncio
    async def test_get_delivery_rate__not_found__raised_exception(
        self,
        db_session_in_active_transaction,
        get_delivery_rate_repo_input,
        assert_num_queries,
    ):
        # act
        with pytest.raises(NotFoundException) as exc:
            async with assert_num_queries(1):
                await self.repo.get_delivery_rate(repo_input=get_delivery_rate_repo_input(id=999_999_999))

        # assert
        assert exc.value.code == 'DELIVERY_RATE_NOT_FOUND'
        assert str(exc.value) == 'Тариф доставки id: 999999999 не найден.'
