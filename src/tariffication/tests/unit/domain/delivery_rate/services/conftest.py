from __future__ import annotations

import datetime as dt
from collections.abc import Callable
from decimal import Decimal

import pytest

from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesInMemoryRepo
from src.tariffication.domain.delivery_rate.common_dto import DirectionCostArgumentDTO
from src.tariffication.domain.delivery_rate.repo_dto import CreateDeliveryRateRepoInput
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.argument import CreateDeliveryRateArgument
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.service import (
    CreateDeliveryRateDomainService,
)
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.argument import UpdateDeliveryRateArgument
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.service import (
    UpdateDeliveryRateDomainService,
)
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)


CREATE_DELIVERY_RATE_TEST_USER_ID = 1
CREATE_DELIVERY_RATE_TEST_REGION_IDS = [103, 104]
CREATE_DELIVERY_RATE_TEST_RAILWAY_STATION_IDS = [105, 106]
CREATE_DELIVERY_RATE_TEST_DIRECTION_REGION_ID = 101
CREATE_DELIVERY_RATE_TEST_DIRECTION_RAILWAY_STATION_ID = 102
CREATE_DELIVERY_RATE_TEST_VEHICLE_TYPE_IDS = [201, 202]
CREATE_DELIVERY_RATE_TEST_PRODUCT_GROUP_IDS = [301, 302]
CREATE_DELIVERY_RATE_TEST_PERIOD_START_AT = dt.datetime(2026, 6, 1, 0, 0, 0, tzinfo=dt.UTC)
CREATE_DELIVERY_RATE_TEST_PERIOD_END_AT = dt.datetime(2026, 12, 31, 23, 59, 59, tzinfo=dt.UTC)
CREATE_DELIVERY_RATE_TEST_COMMENT = 'pytest.create_delivery_rate_domain_service'
UPDATE_DELIVERY_RATE_TEST_DELIVERY_RATE_ID = 1
UPDATE_DELIVERY_RATE_TEST_COMMENT = 'pytest.update_delivery_rate_domain_service'


@pytest.fixture
def delivery_rates_in_memory_repo() -> DeliveryRatesInMemoryRepo:
    return DeliveryRatesInMemoryRepo()


@pytest.fixture
def create_delivery_rate_domain_service(
    delivery_rates_in_memory_repo: DeliveryRatesInMemoryRepo,
) -> CreateDeliveryRateDomainService:
    return CreateDeliveryRateDomainService(repo=delivery_rates_in_memory_repo)


@pytest.fixture
def create_delivery_rate_domain_service_factory() -> Callable[..., CreateDeliveryRateDomainService]:
    def _factory(
        *,
        is_regions_exist: bool = True,
        is_railway_stations_exist: bool = True,
        is_vehicle_types_exist: bool = True,
        is_product_groups_exist: bool = True,
    ) -> CreateDeliveryRateDomainService:
        repo = DeliveryRatesInMemoryRepo()
        repo.is_regions_exist = is_regions_exist
        repo.is_railway_stations_exist = is_railway_stations_exist
        repo.is_vehicle_types_exist = is_vehicle_types_exist
        repo.is_product_groups_exist = is_product_groups_exist
        return CreateDeliveryRateDomainService(repo=repo)

    return _factory


@pytest.fixture
def update_delivery_rate_domain_service(
    delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
) -> UpdateDeliveryRateDomainService:
    return UpdateDeliveryRateDomainService(repo=delivery_rates_in_memory_repo_with_existing_delivery_rate)


@pytest.fixture
def update_delivery_rate_domain_service_factory() -> Callable[..., UpdateDeliveryRateDomainService]:
    def _factory(
        *,
        is_exists: bool = True,
        is_regions_exist: bool = True,
        is_railway_stations_exist: bool = True,
        is_vehicle_types_exist: bool = True,
        is_product_groups_exist: bool = True,
        with_existing_delivery_rate: bool = True,
    ) -> UpdateDeliveryRateDomainService:
        repo = DeliveryRatesInMemoryRepo()
        repo.is_exists = is_exists
        repo.is_regions_exist = is_regions_exist
        repo.is_railway_stations_exist = is_railway_stations_exist
        repo.is_vehicle_types_exist = is_vehicle_types_exist
        repo.is_product_groups_exist = is_product_groups_exist
        if with_existing_delivery_rate:
            repo.last_id = UPDATE_DELIVERY_RATE_TEST_DELIVERY_RATE_ID
            repo.created_objects.append(
                {
                    UPDATE_DELIVERY_RATE_TEST_DELIVERY_RATE_ID: CreateDeliveryRateRepoInput(
                        user_id=CREATE_DELIVERY_RATE_TEST_USER_ID,
                        railway_station_ids=CREATE_DELIVERY_RATE_TEST_RAILWAY_STATION_IDS,
                        region_ids=CREATE_DELIVERY_RATE_TEST_REGION_IDS,
                        period_start_at=CREATE_DELIVERY_RATE_TEST_PERIOD_START_AT,
                        period_end_at=CREATE_DELIVERY_RATE_TEST_PERIOD_END_AT,
                        time_control_type=TimeControlTypesEnum.VIOLATION_WARNINGS,
                        delivery_rule=DeliveryRulesEnum.DEFAULT,
                        transportation_type=TransportationTypesEnum.AUTO,
                        currency=CurrencyEnum.RUB,
                        is_sum_with_vat=True,
                        is_time_in_hours=True,
                        direction_costs=[],
                        comment=CREATE_DELIVERY_RATE_TEST_COMMENT,
                    ),
                },
            )
        return UpdateDeliveryRateDomainService(repo=repo)

    return _factory


@pytest.fixture
async def delivery_rates_in_memory_repo_with_existing_delivery_rate(
    delivery_rates_in_memory_repo: DeliveryRatesInMemoryRepo,
    create_delivery_rate_domain_service: CreateDeliveryRateDomainService,
    create_delivery_rate_argument: CreateDeliveryRateArgument,
) -> DeliveryRatesInMemoryRepo:
    await create_delivery_rate_domain_service.execute(create_delivery_rate_argument)
    return delivery_rates_in_memory_repo


@pytest.fixture
def create_delivery_rate_direction_cost_argument_factory() -> Callable[..., DirectionCostArgumentDTO]:
    def _factory(**kwargs: object) -> DirectionCostArgumentDTO:
        base: dict[str, object] = {
            'region_id': None,
            'railway_station_id': None,
            'vehicle_type_id': CREATE_DELIVERY_RATE_TEST_VEHICLE_TYPE_IDS[0],
            'product_group_ids': [],
            'customer_delivery_cost': Decimal('100.00'),
            'expeditor_delivery_cost': Decimal('80.00'),
            'vat': VATEnum.VAT_TWENTY_TWO,
            'gross_weight': 1_000,
            'search_time': Decimal('1.00'),
            'delivery_time': Decimal('2.00'),
        }
        base.update(kwargs)
        return DirectionCostArgumentDTO(**base)

    return _factory


@pytest.fixture
def create_delivery_rate_argument_factory(
    create_delivery_rate_direction_cost_argument_factory: Callable[..., DirectionCostArgumentDTO],
) -> Callable[..., CreateDeliveryRateArgument]:
    def _factory(**kwargs: object) -> CreateDeliveryRateArgument:
        if 'direction_costs' not in kwargs:
            kwargs['direction_costs'] = [
                create_delivery_rate_direction_cost_argument_factory(
                    region_id=CREATE_DELIVERY_RATE_TEST_DIRECTION_REGION_ID,
                    railway_station_id=None,
                    vehicle_type_id=CREATE_DELIVERY_RATE_TEST_VEHICLE_TYPE_IDS[0],
                    product_group_ids=[CREATE_DELIVERY_RATE_TEST_PRODUCT_GROUP_IDS[0]],
                ),
                create_delivery_rate_direction_cost_argument_factory(
                    region_id=None,
                    railway_station_id=CREATE_DELIVERY_RATE_TEST_DIRECTION_RAILWAY_STATION_ID,
                    vehicle_type_id=CREATE_DELIVERY_RATE_TEST_VEHICLE_TYPE_IDS[1],
                    product_group_ids=[CREATE_DELIVERY_RATE_TEST_PRODUCT_GROUP_IDS[1]],
                ),
            ]
        base: dict[str, object] = {
            'user_id': CREATE_DELIVERY_RATE_TEST_USER_ID,
            'railway_station_ids': CREATE_DELIVERY_RATE_TEST_RAILWAY_STATION_IDS,
            'region_ids': CREATE_DELIVERY_RATE_TEST_REGION_IDS,
            'period_start_at': CREATE_DELIVERY_RATE_TEST_PERIOD_START_AT,
            'period_end_at': CREATE_DELIVERY_RATE_TEST_PERIOD_END_AT,
            'time_control_type': TimeControlTypesEnum.VIOLATION_WARNINGS,
            'delivery_rule': DeliveryRulesEnum.DEFAULT,
            'transportation_type': TransportationTypesEnum.AUTO,
            'currency': CurrencyEnum.RUB,
            'is_sum_with_vat': True,
            'is_time_in_hours': True,
            'comment': CREATE_DELIVERY_RATE_TEST_COMMENT,
        }
        base.update(kwargs)
        return CreateDeliveryRateArgument(**base)

    return _factory


@pytest.fixture
def create_delivery_rate_argument(
    create_delivery_rate_argument_factory: Callable[..., CreateDeliveryRateArgument],
) -> CreateDeliveryRateArgument:
    return create_delivery_rate_argument_factory()


@pytest.fixture
def update_delivery_rate_direction_cost_argument_factory() -> Callable[..., DirectionCostArgumentDTO]:
    def _factory(**kwargs: object) -> DirectionCostArgumentDTO:
        base: dict[str, object] = {
            'region_id': None,
            'railway_station_id': None,
            'vehicle_type_id': CREATE_DELIVERY_RATE_TEST_VEHICLE_TYPE_IDS[0],
            'product_group_ids': [],
            'customer_delivery_cost': Decimal('100.00'),
            'expeditor_delivery_cost': Decimal('80.00'),
            'vat': VATEnum.VAT_TWENTY_TWO,
            'gross_weight': 1_000,
            'search_time': Decimal('1.00'),
            'delivery_time': Decimal('2.00'),
        }
        base.update(kwargs)
        return DirectionCostArgumentDTO(**base)

    return _factory


@pytest.fixture
def update_delivery_rate_argument_factory(
    update_delivery_rate_direction_cost_argument_factory: Callable[..., DirectionCostArgumentDTO],
    delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
) -> Callable[..., UpdateDeliveryRateArgument]:
    def _factory(**kwargs: object) -> UpdateDeliveryRateArgument:
        if 'direction_costs' not in kwargs:
            kwargs['direction_costs'] = [
                update_delivery_rate_direction_cost_argument_factory(
                    region_id=CREATE_DELIVERY_RATE_TEST_DIRECTION_REGION_ID,
                    railway_station_id=None,
                    vehicle_type_id=CREATE_DELIVERY_RATE_TEST_VEHICLE_TYPE_IDS[0],
                    product_group_ids=[CREATE_DELIVERY_RATE_TEST_PRODUCT_GROUP_IDS[0]],
                ),
                update_delivery_rate_direction_cost_argument_factory(
                    region_id=None,
                    railway_station_id=CREATE_DELIVERY_RATE_TEST_DIRECTION_RAILWAY_STATION_ID,
                    vehicle_type_id=CREATE_DELIVERY_RATE_TEST_VEHICLE_TYPE_IDS[1],
                    product_group_ids=[CREATE_DELIVERY_RATE_TEST_PRODUCT_GROUP_IDS[1]],
                ),
            ]
        if 'id' not in kwargs:
            kwargs['id'] = delivery_rates_in_memory_repo_with_existing_delivery_rate.last_id
        base: dict[str, object] = {
            'railway_station_ids': CREATE_DELIVERY_RATE_TEST_RAILWAY_STATION_IDS,
            'region_ids': CREATE_DELIVERY_RATE_TEST_REGION_IDS,
            'period_start_at': CREATE_DELIVERY_RATE_TEST_PERIOD_START_AT,
            'period_end_at': CREATE_DELIVERY_RATE_TEST_PERIOD_END_AT,
            'time_control_type': TimeControlTypesEnum.VIOLATION_WARNINGS,
            'delivery_rule': DeliveryRulesEnum.DEFAULT,
            'transportation_type': TransportationTypesEnum.AUTO,
            'currency': CurrencyEnum.RUB,
            'is_sum_with_vat': True,
            'is_time_in_hours': True,
            'comment': UPDATE_DELIVERY_RATE_TEST_COMMENT,
        }
        base.update(kwargs)
        return UpdateDeliveryRateArgument(**base)

    return _factory


@pytest.fixture
def update_delivery_rate_argument(
    update_delivery_rate_argument_factory: Callable[..., UpdateDeliveryRateArgument],
) -> UpdateDeliveryRateArgument:
    return update_delivery_rate_argument_factory()
