from __future__ import annotations

import datetime as dt
from collections.abc import Callable
from decimal import Decimal

import pytest

from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.dto import PeriodDTO
from src.shared_kernel.application.enums import OutboxEventStatusesEnum
from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.adapters.outbox.event_mapper import event_mapper
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesInMemoryRepo
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.action import CreateDeliveryRateAction
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.command import CreateDeliveryRateCommand
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.action import UpdateDeliveryRateAction
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.command import UpdateDeliveryRateCommand
from src.tariffication.application.delivery_rate.common_dto import DirectionCostDTO
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.service import (
    CreateDeliveryRateDomainService,
)
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.service import (
    UpdateDeliveryRateDomainService,
)
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)


CREATE_DELIVERY_RATE_ACTION_TEST_USER_ID = 1
CREATE_DELIVERY_RATE_ACTION_TEST_REGION_IDS = [103, 104]
CREATE_DELIVERY_RATE_ACTION_TEST_RAILWAY_STATION_IDS = [105, 106]
CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID = 101
CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID = 102
CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS = [201, 202]
CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS = [301, 302]
CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_START_AT = dt.datetime(
    2026,
    6,
    1,
    0,
    0,
    0,
    tzinfo=dt.UTC,
)
CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_END_AT = dt.datetime(
    2026,
    12,
    31,
    23,
    59,
    59,
    tzinfo=dt.UTC,
)
CREATE_DELIVERY_RATE_ACTION_TEST_COMMENT = 'pytest.create_delivery_rate_action'
UPDATE_DELIVERY_RATE_ACTION_TEST_COMMENT = 'pytest.update_delivery_rate_action'


@pytest.fixture
def delivery_rates_in_memory_repo() -> DeliveryRatesInMemoryRepo:
    return DeliveryRatesInMemoryRepo()


@pytest.fixture
def create_delivery_rate_domain_service(
    delivery_rates_in_memory_repo: DeliveryRatesInMemoryRepo,
) -> CreateDeliveryRateDomainService:
    return CreateDeliveryRateDomainService(repo=delivery_rates_in_memory_repo)


@pytest.fixture
def in_memory_uow() -> AsyncInMemoryUnitOfWork:
    return AsyncInMemoryUnitOfWork()


@pytest.fixture
def stub_logger() -> StubLogger:
    return StubLogger()


@pytest.fixture
def in_memory_outbox(stub_logger: StubLogger) -> InMemoryOutbox:
    return InMemoryOutbox(
        event_mapper=event_mapper,
        logger=stub_logger,
        status_for_retrieval=OutboxEventStatusesEnum.NEW,
    )


@pytest.fixture
def create_delivery_rate_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    create_delivery_rate_domain_service: CreateDeliveryRateDomainService,
) -> CreateDeliveryRateAction:
    return CreateDeliveryRateAction(
        uow=in_memory_uow,
        logger=stub_logger,
        outbox=in_memory_outbox,
        domain_service=create_delivery_rate_domain_service,
    )


@pytest.fixture
def create_delivery_rate_direction_cost_dto_factory() -> Callable[..., DirectionCostDTO]:
    def _factory(**kwargs: object) -> DirectionCostDTO:
        base: dict[str, object] = {
            'region_id': None,
            'railway_station_id': None,
            'vehicle_type_id': CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[0],
            'product_group_ids': [],
            'customer_delivery_cost': Decimal('100.00'),
            'expeditor_delivery_cost': Decimal('80.00'),
            'vat': VATEnum.VAT_TWENTY_TWO,
            'gross_weight': 1_000,
            'search_time': Decimal('1.00'),
            'delivery_time': Decimal('2.00'),
        }
        base.update(kwargs)
        return DirectionCostDTO(**base)

    return _factory


@pytest.fixture
def create_delivery_rate_command_factory(
    create_delivery_rate_direction_cost_dto_factory: Callable[..., DirectionCostDTO],
) -> Callable[..., CreateDeliveryRateCommand]:
    def _factory(**kwargs: object) -> CreateDeliveryRateCommand:
        if 'direction_costs' not in kwargs:
            kwargs['direction_costs'] = [
                create_delivery_rate_direction_cost_dto_factory(
                    region_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID,
                    railway_station_id=None,
                    vehicle_type_id=CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[0],
                    product_group_ids=[CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS[0]],
                ),
                create_delivery_rate_direction_cost_dto_factory(
                    region_id=None,
                    railway_station_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID,
                    vehicle_type_id=CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[1],
                    product_group_ids=[CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS[1]],
                ),
            ]
        if 'period' not in kwargs:
            kwargs['period'] = PeriodDTO(
                start_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_START_AT,
                end_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_END_AT,
            )
        base: dict[str, object] = {
            'user_id': CREATE_DELIVERY_RATE_ACTION_TEST_USER_ID,
            'railway_station_ids': CREATE_DELIVERY_RATE_ACTION_TEST_RAILWAY_STATION_IDS,
            'region_ids': CREATE_DELIVERY_RATE_ACTION_TEST_REGION_IDS,
            'time_control_type': TimeControlTypesEnum.VIOLATION_WARNINGS,
            'delivery_rule': DeliveryRulesEnum.DEFAULT,
            'transportation_type': TransportationTypesEnum.AUTO,
            'currency': CurrencyEnum.RUB,
            'is_sum_with_vat': True,
            'is_time_in_hours': True,
            'comment': CREATE_DELIVERY_RATE_ACTION_TEST_COMMENT,
        }
        base.update(kwargs)
        return CreateDeliveryRateCommand(**base)

    return _factory


@pytest.fixture
def create_delivery_rate_command(
    create_delivery_rate_command_factory: Callable[..., CreateDeliveryRateCommand],
) -> CreateDeliveryRateCommand:
    return create_delivery_rate_command_factory()


@pytest.fixture
def create_delivery_rate_command_with_both_region_and_railway_station_in_direction_cost(
    create_delivery_rate_command_factory: Callable[..., CreateDeliveryRateCommand],
    create_delivery_rate_direction_cost_dto_factory: Callable[..., DirectionCostDTO],
) -> CreateDeliveryRateCommand:
    return create_delivery_rate_command_factory(
        direction_costs=[
            create_delivery_rate_direction_cost_dto_factory(
                region_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID,
                railway_station_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID,
            ),
        ],
    )


@pytest.fixture
async def delivery_rates_in_memory_repo_with_existing_delivery_rate(
    delivery_rates_in_memory_repo: DeliveryRatesInMemoryRepo,
    create_delivery_rate_domain_service: CreateDeliveryRateDomainService,
    create_delivery_rate_command: CreateDeliveryRateCommand,
) -> DeliveryRatesInMemoryRepo:
    await create_delivery_rate_domain_service.execute(create_delivery_rate_command.to_argument())
    return delivery_rates_in_memory_repo


@pytest.fixture
def update_delivery_rate_domain_service(
    delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
) -> UpdateDeliveryRateDomainService:
    return UpdateDeliveryRateDomainService(repo=delivery_rates_in_memory_repo_with_existing_delivery_rate)


@pytest.fixture
def update_delivery_rate_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    update_delivery_rate_domain_service: UpdateDeliveryRateDomainService,
) -> UpdateDeliveryRateAction:
    return UpdateDeliveryRateAction(
        uow=in_memory_uow,
        logger=stub_logger,
        outbox=in_memory_outbox,
        domain_service=update_delivery_rate_domain_service,
    )


@pytest.fixture
def update_delivery_rate_direction_cost_dto_factory() -> Callable[..., DirectionCostDTO]:
    def _factory(**kwargs: object) -> DirectionCostDTO:
        base: dict[str, object] = {
            'region_id': None,
            'railway_station_id': None,
            'vehicle_type_id': CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[0],
            'product_group_ids': [],
            'customer_delivery_cost': Decimal('100.00'),
            'expeditor_delivery_cost': Decimal('80.00'),
            'vat': VATEnum.VAT_TWENTY_TWO,
            'gross_weight': 1_000,
            'search_time': Decimal('1.00'),
            'delivery_time': Decimal('2.00'),
        }
        base.update(kwargs)
        return DirectionCostDTO(**base)

    return _factory


@pytest.fixture
def update_delivery_rate_command_factory(
    update_delivery_rate_direction_cost_dto_factory: Callable[..., DirectionCostDTO],
    delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
) -> Callable[..., UpdateDeliveryRateCommand]:
    def _factory(**kwargs: object) -> UpdateDeliveryRateCommand:
        if 'direction_costs' not in kwargs:
            kwargs['direction_costs'] = [
                update_delivery_rate_direction_cost_dto_factory(
                    region_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID,
                    railway_station_id=None,
                    vehicle_type_id=CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[0],
                    product_group_ids=[CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS[0]],
                ),
                update_delivery_rate_direction_cost_dto_factory(
                    region_id=None,
                    railway_station_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID,
                    vehicle_type_id=CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[1],
                    product_group_ids=[CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS[1]],
                ),
            ]
        if 'period' not in kwargs:
            kwargs['period'] = PeriodDTO(
                start_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_START_AT,
                end_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_END_AT,
            )
        if 'id' not in kwargs:
            kwargs['id'] = delivery_rates_in_memory_repo_with_existing_delivery_rate.last_id
        base: dict[str, object] = {
            'railway_station_ids': CREATE_DELIVERY_RATE_ACTION_TEST_RAILWAY_STATION_IDS,
            'region_ids': CREATE_DELIVERY_RATE_ACTION_TEST_REGION_IDS,
            'time_control_type': TimeControlTypesEnum.VIOLATION_WARNINGS,
            'delivery_rule': DeliveryRulesEnum.DEFAULT,
            'transportation_type': TransportationTypesEnum.AUTO,
            'currency': CurrencyEnum.RUB,
            'is_sum_with_vat': True,
            'is_time_in_hours': True,
            'comment': UPDATE_DELIVERY_RATE_ACTION_TEST_COMMENT,
        }
        base.update(kwargs)
        return UpdateDeliveryRateCommand(**base)

    return _factory


@pytest.fixture
def update_delivery_rate_command(
    update_delivery_rate_command_factory: Callable[..., UpdateDeliveryRateCommand],
) -> UpdateDeliveryRateCommand:
    return update_delivery_rate_command_factory()


@pytest.fixture
def update_delivery_rate_command_with_both_region_and_railway_station_in_direction_cost(
    update_delivery_rate_command_factory: Callable[..., UpdateDeliveryRateCommand],
    update_delivery_rate_direction_cost_dto_factory: Callable[..., DirectionCostDTO],
) -> UpdateDeliveryRateCommand:
    return update_delivery_rate_command_factory(
        direction_costs=[
            update_delivery_rate_direction_cost_dto_factory(
                region_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID,
                railway_station_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID,
            ),
        ],
    )
