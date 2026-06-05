from __future__ import annotations

from collections.abc import Callable

import pytest

from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesInMemoryRepo
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.argument import CreateDeliveryRateArgument
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.domain_event import (
    DeliveryRateCreatedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.service import (
    CreateDeliveryRateDomainService,
)


class TestCreateDeliveryRateDomainService:
    @pytest.fixture(autouse=True)
    def setup(self, create_delivery_rate_domain_service: CreateDeliveryRateDomainService):
        self.service = create_delivery_rate_domain_service

    @pytest.mark.asyncio
    async def test_execute__valid_argument__passes_expected_dto_to_repo(
        self,
        delivery_rates_in_memory_repo: DeliveryRatesInMemoryRepo,
        create_delivery_rate_argument: CreateDeliveryRateArgument,
    ) -> None:
        # arrange
        argument = create_delivery_rate_argument

        # act
        await self.service.execute(argument)

        # assert
        assert len(delivery_rates_in_memory_repo.created_objects) == 1
        repo_dto = next(iter(delivery_rates_in_memory_repo.created_objects[-1].values()))
        assert repo_dto.user_id == argument.user_id
        assert repo_dto.railway_station_ids == argument.railway_station_ids
        assert repo_dto.region_ids == argument.region_ids
        assert repo_dto.period_start_at == argument.period_start_at
        assert repo_dto.period_end_at == argument.period_end_at
        assert repo_dto.time_control_type == argument.time_control_type
        assert repo_dto.delivery_rule == argument.delivery_rule
        assert repo_dto.transportation_type == argument.transportation_type
        assert repo_dto.currency == argument.currency
        assert repo_dto.is_sum_with_vat == argument.is_sum_with_vat
        assert repo_dto.is_time_in_hours == argument.is_time_in_hours
        assert repo_dto.comment == argument.comment
        assert len(repo_dto.direction_costs) == len(argument.direction_costs)
        for repo_direction_cost, argument_direction_cost in zip(
            repo_dto.direction_costs,
            argument.direction_costs,
            strict=True,
        ):
            assert repo_direction_cost.region_id == argument_direction_cost.region_id
            assert repo_direction_cost.railway_station_id == argument_direction_cost.railway_station_id
            assert repo_direction_cost.vehicle_type_id == argument_direction_cost.vehicle_type_id
            assert repo_direction_cost.product_group_ids == argument_direction_cost.product_group_ids
            assert repo_direction_cost.customer_delivery_cost == argument_direction_cost.customer_delivery_cost
            assert repo_direction_cost.expeditor_delivery_cost == argument_direction_cost.expeditor_delivery_cost
            assert repo_direction_cost.vat == argument_direction_cost.vat
            assert repo_direction_cost.gross_weight == argument_direction_cost.gross_weight
            assert repo_direction_cost.search_time == argument_direction_cost.search_time
            assert repo_direction_cost.delivery_time == argument_direction_cost.delivery_time

    @pytest.mark.asyncio
    async def test_execute__valid_argument__returns_domain_result_with_id_event_and_message(
        self,
        delivery_rates_in_memory_repo: DeliveryRatesInMemoryRepo,
        create_delivery_rate_argument: CreateDeliveryRateArgument,
    ) -> None:
        # arrange
        argument = create_delivery_rate_argument

        # act
        result = await self.service.execute(argument)

        # assert
        assert result.data.id == delivery_rates_in_memory_repo.last_id
        assert len(result.events) == 1
        assert isinstance(result.events[0], DeliveryRateCreatedDomainEvent)
        assert result.events[0].id == result.data.id
        assert result.message == f'Создан тариф доставки id={result.data.id}'

    @pytest.mark.asyncio
    async def test_execute__regions_not_exist__raises_not_found_exception(
        self,
        create_delivery_rate_domain_service_factory: Callable[..., CreateDeliveryRateDomainService],
        create_delivery_rate_argument: CreateDeliveryRateArgument,
    ) -> None:
        # arrange
        service = create_delivery_rate_domain_service_factory(is_regions_exist=False)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(create_delivery_rate_argument)

        # assert
        assert str(exc_info.value) == 'Один или несколько регионов не найдены.'
        assert exc_info.value.code == 'REGIONS_EXIST'
        assert len(service.repo.created_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__railway_stations_not_exist__raises_not_found_exception(
        self,
        create_delivery_rate_domain_service_factory: Callable[..., CreateDeliveryRateDomainService],
        create_delivery_rate_argument: CreateDeliveryRateArgument,
    ) -> None:
        # arrange
        service = create_delivery_rate_domain_service_factory(is_railway_stations_exist=False)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(create_delivery_rate_argument)

        # assert
        assert str(exc_info.value) == 'Одина или несколько ЖД станций не найдены.'
        assert exc_info.value.code == 'RAILWAY_STATIONS_EXIST'
        assert len(service.repo.created_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__vehicle_types_not_exist__raises_not_found_exception(
        self,
        create_delivery_rate_domain_service_factory: Callable[..., CreateDeliveryRateDomainService],
        create_delivery_rate_argument: CreateDeliveryRateArgument,
    ) -> None:
        # arrange
        service = create_delivery_rate_domain_service_factory(is_vehicle_types_exist=False)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(create_delivery_rate_argument)

        # assert
        assert str(exc_info.value) == 'Один или несколько видов транспортных средств не найдены.'
        assert exc_info.value.code == 'VEHICLE_TYPES_EXIST'
        assert len(service.repo.created_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__product_groups_not_exist__raises_not_found_exception(
        self,
        create_delivery_rate_domain_service_factory: Callable[..., CreateDeliveryRateDomainService],
        create_delivery_rate_argument: CreateDeliveryRateArgument,
    ) -> None:
        # arrange
        service = create_delivery_rate_domain_service_factory(is_product_groups_exist=False)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(create_delivery_rate_argument)

        # assert
        assert str(exc_info.value) == 'Одна или несколько групп товаров не найдены.'
        assert exc_info.value.code == 'PRODUCT_GROUPS_EXIST'
        assert len(service.repo.created_objects) == 0
