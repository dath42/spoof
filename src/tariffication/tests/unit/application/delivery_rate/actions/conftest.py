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
from src.tariffication.application.delivery_rate.actions.change_delivery_rate_status.action import (
    ChangeDeliveryRateStatusAction,
)
from src.tariffication.application.delivery_rate.actions.change_delivery_rate_status.command import (
    ChangeDeliveryRateStatusCommand,
)
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.action import CreateDeliveryRateAction
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.command import CreateDeliveryRateCommand
from src.tariffication.application.delivery_rate.actions.expire_delivery_rates.action import ExpireDeliveryRatesAction
from src.tariffication.application.delivery_rate.actions.expire_delivery_rates.command import ExpireDeliveryRatesCommand
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.action import UpdateDeliveryRateAction
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.command import UpdateDeliveryRateCommand
from src.tariffication.application.delivery_rate.common_dto import DirectionCostDTO
from src.tariffication.domain.delivery_rate.repo_dto import CreateDeliveryRateRepoInput
from src.tariffication.domain.delivery_rate.services.change_status.service import ChangeDeliveryRateStatusDomainService
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.service import (
    CreateDeliveryRateDomainService,
)
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.service import (
    ExpireDeliveryRatesDomainService,
)
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.service import (
    UpdateDeliveryRateDomainService,
)
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    GrossWeightTypesEnum,
    StatusesEnum,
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
CHANGE_DELIVERY_RATE_STATUS_ACTION_TEST_STATUS = StatusesEnum.ACTIVE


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
    def _factory(
        *,
        region_id: int | None = None,
        railway_station_id: int | None = None,
        vehicle_type_ids: tuple[int, ...] = (CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[0],),
        product_group_ids: tuple[int, ...] = (),
        customer_delivery_cost: Decimal = Decimal('100.00'),
        expeditor_delivery_cost: Decimal = Decimal('80.00'),
        vat: VATEnum = VATEnum.VAT_TWENTY_TWO,
        gross_weight: GrossWeightTypesEnum = GrossWeightTypesEnum.UP_TO_5_TONS,
        search_time: Decimal = Decimal('1.00'),
        delivery_time: Decimal = Decimal('2.00'),
    ) -> DirectionCostDTO:
        return DirectionCostDTO(
            region_id=region_id,
            railway_station_id=railway_station_id,
            vehicle_type_ids=vehicle_type_ids,
            product_group_ids=product_group_ids,
            customer_delivery_cost=customer_delivery_cost,
            expeditor_delivery_cost=expeditor_delivery_cost,
            vat=vat,
            gross_weight=gross_weight,
            search_time=search_time,
            delivery_time=delivery_time,
        )

    return _factory


@pytest.fixture
def create_delivery_rate_command_factory(
    create_delivery_rate_direction_cost_dto_factory: Callable[..., DirectionCostDTO],
) -> Callable[..., CreateDeliveryRateCommand]:
    def _factory(
        *,
        user_id: int = CREATE_DELIVERY_RATE_ACTION_TEST_USER_ID,
        railway_station_ids: tuple[int, ...] = tuple(CREATE_DELIVERY_RATE_ACTION_TEST_RAILWAY_STATION_IDS),
        region_ids: tuple[int, ...] = tuple(CREATE_DELIVERY_RATE_ACTION_TEST_REGION_IDS),
        period: PeriodDTO | None = None,
        time_control_type: TimeControlTypesEnum = TimeControlTypesEnum.VIOLATION_WARNINGS,
        delivery_rule: DeliveryRulesEnum = DeliveryRulesEnum.DEFAULT,
        transportation_type: TransportationTypesEnum = TransportationTypesEnum.AUTO,
        currency: CurrencyEnum = CurrencyEnum.RUB,
        is_sum_with_vat: bool = True,
        is_time_in_hours: bool = True,
        direction_costs: tuple[DirectionCostDTO, ...] | None = None,
        comment: str | None = CREATE_DELIVERY_RATE_ACTION_TEST_COMMENT,
    ) -> CreateDeliveryRateCommand:
        if direction_costs is None:
            direction_costs = (
                create_delivery_rate_direction_cost_dto_factory(
                    region_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID,
                    railway_station_id=None,
                    vehicle_type_ids=(CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[0],),
                    product_group_ids=(CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS[0],),
                ),
                create_delivery_rate_direction_cost_dto_factory(
                    region_id=None,
                    railway_station_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID,
                    vehicle_type_ids=(CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[1],),
                    product_group_ids=(CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS[1],),
                ),
            )
        if period is None:
            period = PeriodDTO(
                start_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_START_AT,
                end_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_END_AT,
            )
        return CreateDeliveryRateCommand(
            user_id=user_id,
            railway_station_ids=railway_station_ids,
            region_ids=region_ids,
            period=period,
            time_control_type=time_control_type,
            delivery_rule=delivery_rule,
            transportation_type=transportation_type,
            currency=currency,
            is_sum_with_vat=is_sum_with_vat,
            is_time_in_hours=is_time_in_hours,
            direction_costs=direction_costs,
            comment=comment,
        )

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
        direction_costs=(
            create_delivery_rate_direction_cost_dto_factory(
                region_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID,
                railway_station_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID,
            ),
        ),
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
    def _factory(
        *,
        region_id: int | None = None,
        railway_station_id: int | None = None,
        vehicle_type_ids: tuple[int, ...] = (CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[0],),
        product_group_ids: tuple[int, ...] = (),
        customer_delivery_cost: Decimal = Decimal('100.00'),
        expeditor_delivery_cost: Decimal = Decimal('80.00'),
        vat: VATEnum = VATEnum.VAT_TWENTY_TWO,
        gross_weight: GrossWeightTypesEnum = GrossWeightTypesEnum.UP_TO_5_TONS,
        search_time: Decimal = Decimal('1.00'),
        delivery_time: Decimal = Decimal('2.00'),
    ) -> DirectionCostDTO:
        return DirectionCostDTO(
            region_id=region_id,
            railway_station_id=railway_station_id,
            vehicle_type_ids=vehicle_type_ids,
            product_group_ids=product_group_ids,
            customer_delivery_cost=customer_delivery_cost,
            expeditor_delivery_cost=expeditor_delivery_cost,
            vat=vat,
            gross_weight=gross_weight,
            search_time=search_time,
            delivery_time=delivery_time,
        )

    return _factory


@pytest.fixture
def update_delivery_rate_command_factory(
    update_delivery_rate_direction_cost_dto_factory: Callable[..., DirectionCostDTO],
    delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
) -> Callable[..., UpdateDeliveryRateCommand]:
    def _factory(
        *,
        id: int | None = None,
        railway_station_ids: tuple[int, ...] = tuple(CREATE_DELIVERY_RATE_ACTION_TEST_RAILWAY_STATION_IDS),
        region_ids: tuple[int, ...] = tuple(CREATE_DELIVERY_RATE_ACTION_TEST_REGION_IDS),
        period: PeriodDTO | None = None,
        time_control_type: TimeControlTypesEnum = TimeControlTypesEnum.VIOLATION_WARNINGS,
        delivery_rule: DeliveryRulesEnum = DeliveryRulesEnum.DEFAULT,
        transportation_type: TransportationTypesEnum = TransportationTypesEnum.AUTO,
        currency: CurrencyEnum = CurrencyEnum.RUB,
        is_sum_with_vat: bool = True,
        is_time_in_hours: bool = True,
        direction_costs: tuple[DirectionCostDTO, ...] | None = None,
        comment: str | None = UPDATE_DELIVERY_RATE_ACTION_TEST_COMMENT,
    ) -> UpdateDeliveryRateCommand:
        if direction_costs is None:
            direction_costs = (
                update_delivery_rate_direction_cost_dto_factory(
                    region_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID,
                    railway_station_id=None,
                    vehicle_type_ids=(CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[0],),
                    product_group_ids=(CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS[0],),
                ),
                update_delivery_rate_direction_cost_dto_factory(
                    region_id=None,
                    railway_station_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID,
                    vehicle_type_ids=(CREATE_DELIVERY_RATE_ACTION_TEST_VEHICLE_TYPE_IDS[1],),
                    product_group_ids=(CREATE_DELIVERY_RATE_ACTION_TEST_PRODUCT_GROUP_IDS[1],),
                ),
            )
        if period is None:
            period = PeriodDTO(
                start_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_START_AT,
                end_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_END_AT,
            )
        return UpdateDeliveryRateCommand(
            id=id if id is not None else delivery_rates_in_memory_repo_with_existing_delivery_rate.last_id,
            railway_station_ids=railway_station_ids,
            region_ids=region_ids,
            period=period,
            time_control_type=time_control_type,
            delivery_rule=delivery_rule,
            transportation_type=transportation_type,
            currency=currency,
            is_sum_with_vat=is_sum_with_vat,
            is_time_in_hours=is_time_in_hours,
            direction_costs=direction_costs,
            comment=comment,
        )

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
        direction_costs=(
            update_delivery_rate_direction_cost_dto_factory(
                region_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_REGION_ID,
                railway_station_id=CREATE_DELIVERY_RATE_ACTION_TEST_DIRECTION_RAILWAY_STATION_ID,
            ),
        ),
    )


@pytest.fixture
def change_delivery_rate_status_domain_service(
    delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
) -> ChangeDeliveryRateStatusDomainService:
    return ChangeDeliveryRateStatusDomainService(repo=delivery_rates_in_memory_repo_with_existing_delivery_rate)


@pytest.fixture
def change_delivery_rate_status_domain_service_factory() -> Callable[..., ChangeDeliveryRateStatusDomainService]:
    def _factory(
        *,
        is_exists: bool = True,
        with_existing_delivery_rate: bool = True,
    ) -> ChangeDeliveryRateStatusDomainService:
        repo = DeliveryRatesInMemoryRepo()
        repo.is_exists = is_exists
        if with_existing_delivery_rate:
            repo.last_id = 1
            repo.created_objects.append(
                {
                    1: CreateDeliveryRateRepoInput(
                        user_id=CREATE_DELIVERY_RATE_ACTION_TEST_USER_ID,
                        railway_station_ids=CREATE_DELIVERY_RATE_ACTION_TEST_RAILWAY_STATION_IDS,
                        region_ids=CREATE_DELIVERY_RATE_ACTION_TEST_REGION_IDS,
                        period_start_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_START_AT,
                        period_end_at=CREATE_DELIVERY_RATE_ACTION_TEST_PERIOD_END_AT,
                        time_control_type=TimeControlTypesEnum.VIOLATION_WARNINGS,
                        delivery_rule=DeliveryRulesEnum.DEFAULT,
                        transportation_type=TransportationTypesEnum.AUTO,
                        currency=CurrencyEnum.RUB,
                        is_sum_with_vat=True,
                        is_time_in_hours=True,
                        direction_costs=[],
                        comment=CREATE_DELIVERY_RATE_ACTION_TEST_COMMENT,
                    ),
                },
            )
        return ChangeDeliveryRateStatusDomainService(repo=repo)

    return _factory


@pytest.fixture
def change_delivery_rate_status_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    change_delivery_rate_status_domain_service: ChangeDeliveryRateStatusDomainService,
) -> ChangeDeliveryRateStatusAction:
    return ChangeDeliveryRateStatusAction(
        uow=in_memory_uow,
        logger=stub_logger,
        outbox=in_memory_outbox,
        domain_service=change_delivery_rate_status_domain_service,
    )


@pytest.fixture
def change_delivery_rate_status_action_factory(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    change_delivery_rate_status_domain_service_factory: Callable[..., ChangeDeliveryRateStatusDomainService],
) -> Callable[..., ChangeDeliveryRateStatusAction]:
    def _factory(
        *,
        is_exists: bool = True,
        with_existing_delivery_rate: bool = True,
    ) -> ChangeDeliveryRateStatusAction:
        return ChangeDeliveryRateStatusAction(
            uow=in_memory_uow,
            logger=stub_logger,
            outbox=in_memory_outbox,
            domain_service=change_delivery_rate_status_domain_service_factory(
                is_exists=is_exists,
                with_existing_delivery_rate=with_existing_delivery_rate,
            ),
        )

    return _factory


@pytest.fixture
def change_delivery_rate_status_command_factory(
    delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
) -> Callable[..., ChangeDeliveryRateStatusCommand]:
    def _factory(
        *,
        id: int | None = None,
        status: StatusesEnum = CHANGE_DELIVERY_RATE_STATUS_ACTION_TEST_STATUS,
    ) -> ChangeDeliveryRateStatusCommand:
        return ChangeDeliveryRateStatusCommand(
            id=id if id is not None else delivery_rates_in_memory_repo_with_existing_delivery_rate.last_id,
            status=status,
        )

    return _factory


@pytest.fixture
def change_delivery_rate_status_command(
    change_delivery_rate_status_command_factory: Callable[..., ChangeDeliveryRateStatusCommand],
) -> ChangeDeliveryRateStatusCommand:
    return change_delivery_rate_status_command_factory()


@pytest.fixture
def expire_delivery_rates_domain_service_factory() -> Callable[..., ExpireDeliveryRatesDomainService]:
    def _factory(*, expired_ids: list[int] | None = None) -> ExpireDeliveryRatesDomainService:
        repo = DeliveryRatesInMemoryRepo()
        if expired_ids is not None:
            repo.expired_ids = expired_ids
        return ExpireDeliveryRatesDomainService(repo=repo)

    return _factory


@pytest.fixture
def expire_delivery_rates_domain_service(
    delivery_rates_in_memory_repo: DeliveryRatesInMemoryRepo,
) -> ExpireDeliveryRatesDomainService:
    return ExpireDeliveryRatesDomainService(repo=delivery_rates_in_memory_repo)


@pytest.fixture
def expire_delivery_rates_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    expire_delivery_rates_domain_service: ExpireDeliveryRatesDomainService,
) -> ExpireDeliveryRatesAction:
    return ExpireDeliveryRatesAction(
        uow=in_memory_uow,
        logger=stub_logger,
        outbox=in_memory_outbox,
        domain_service=expire_delivery_rates_domain_service,
    )


@pytest.fixture
def expire_delivery_rates_action_factory(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    expire_delivery_rates_domain_service_factory: Callable[..., ExpireDeliveryRatesDomainService],
) -> Callable[..., ExpireDeliveryRatesAction]:
    def _factory(**kwargs: object) -> ExpireDeliveryRatesAction:
        return ExpireDeliveryRatesAction(
            uow=in_memory_uow,
            logger=stub_logger,
            outbox=in_memory_outbox,
            domain_service=expire_delivery_rates_domain_service_factory(**kwargs),
        )

    return _factory


@pytest.fixture
def expire_delivery_rates_command() -> ExpireDeliveryRatesCommand:
    return ExpireDeliveryRatesCommand()
