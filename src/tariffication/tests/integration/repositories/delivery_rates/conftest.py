from __future__ import annotations

import datetime as dt
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.adapters.db.models.delivery_rates import DeliveryRate
from src.tariffication.adapters.db.models.reference_books import (
    OKS,
    Division,
    ProductGroup,
    ProductGroupParent,
    RailwayStation,
    Region,
    UOMClassifier,
    VehicleType,
)
from src.tariffication.adapters.db.models.users import ResponsiblePerson, TarifficationUser
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesAlchemyRepo
from src.tariffication.domain.delivery_rate.repo_dto import (
    ChangeDeliveryRateStatusRepoInput,
    CreateDeliveryRateRepoInput,
    DirectionCostRepoDTO,
    UpdateDeliveryRateRepoInput,
)
from src.tariffication.domain.enums import (
    BodyTypesEnum,
    DeliveryRulesEnum,
    GrossWeightTypesEnum,
    LiftingCapacityTypesEnum,
    RegionTypesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
    VehicleTypesEnum,
)


DELIVERY_RATES_TEST_NONEXISTENT_ID = 9_999_999_999
DELIVERY_RATES_TEST_REGION_LATITUDE = '55.7558000'
DELIVERY_RATES_TEST_REGION_LONGITUDE = '37.6173000'
DELIVERY_RATES_TEST_PERIOD_START_AT = dt.datetime(
    2026,
    6,
    1,
    0,
    0,
    0,
    tzinfo=dt.UTC,
)
DELIVERY_RATES_TEST_PERIOD_END_AT = dt.datetime(
    2026,
    12,
    31,
    23,
    59,
    59,
    tzinfo=dt.UTC,
)
DELIVERY_RATES_TEST_COMMENT = 'pytest.delivery_rates.create'
DELIVERY_RATES_TEST_UPDATE_COMMENT = 'pytest.delivery_rates.update'
DELIVERY_RATES_TEST_UPDATE_PERIOD_START_AT = dt.datetime(
    2027,
    1,
    1,
    0,
    0,
    0,
    tzinfo=dt.UTC,
)
DELIVERY_RATES_TEST_UPDATE_PERIOD_END_AT = dt.datetime(
    2027,
    6,
    30,
    23,
    59,
    59,
    tzinfo=dt.UTC,
)
DELIVERY_RATES_TEST_EXPIRE_PAST_PERIOD_END_AT = dt.datetime.now(tz=dt.UTC) - dt.timedelta(days=1)
DELIVERY_RATES_TEST_EXPIRE_FUTURE_PERIOD_END_AT = dt.datetime.now(tz=dt.UTC) + dt.timedelta(days=1)


@dataclass(frozen=True)
class DeliveryRatesCreateSeed:
    user_id: int
    region_ids: list[int]
    railway_station_ids: list[int]
    vehicle_type_ids: list[int]
    product_group_ids: list[int]


@pytest.fixture
def delivery_rates_nonexistent_id() -> int:
    return DELIVERY_RATES_TEST_NONEXISTENT_ID


@pytest.fixture
def delivery_rates_repo(
    db_session_in_active_transaction: AsyncSession,
) -> DeliveryRatesAlchemyRepo:
    return DeliveryRatesAlchemyRepo(session_manager=AsyncAlchemySessionManager())


@pytest.fixture
def delivery_rates_region_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        name: str,
        nested_depth: int = 1,
        region_id: int | None = None,
        is_archived: bool = False,
        type: RegionTypesEnum = RegionTypesEnum.CITY,
    ) -> int:
        row = Region(
            name=name,
            nested_depth=nested_depth,
            region_id=region_id,
            latitude=DELIVERY_RATES_TEST_REGION_LATITUDE,
            longitude=DELIVERY_RATES_TEST_REGION_LONGITUDE,
            type=type,
            is_archived=is_archived,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
async def delivery_rates_two_region_ids(
    delivery_rates_region_insert: Callable[..., Awaitable[int]],
) -> list[int]:
    first_id = await delivery_rates_region_insert(name='pytest.delivery_rates.region-1', is_archived=False)
    second_id = await delivery_rates_region_insert(name='pytest.delivery_rates.region-2', is_archived=False)
    return [first_id, second_id]


@pytest.fixture
async def delivery_rates_active_and_archived_region_ids(
    delivery_rates_region_insert: Callable[..., Awaitable[int]],
) -> list[int]:
    active_id = await delivery_rates_region_insert(
        name='pytest.delivery_rates.region-active',
        is_archived=False,
    )
    archived_id = await delivery_rates_region_insert(
        name='pytest.delivery_rates.region-archived',
        is_archived=True,
    )
    return [active_id, archived_id]


@pytest.fixture
async def delivery_rates_railway_station_region_id(
    delivery_rates_region_insert: Callable[..., Awaitable[int]],
) -> int:
    return await delivery_rates_region_insert(
        name='pytest.delivery_rates.railway_station_region',
        is_archived=False,
    )


@pytest.fixture
def delivery_rates_railway_station_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        name: str,
        region_id: int,
        nested_depth: int = 1,
        railway_station_id: int | None = None,
        esr_code: str | None = None,
        is_archived: bool = False,
    ) -> int:
        row = RailwayStation(
            name=name,
            nested_depth=nested_depth,
            esr_code=esr_code or f'{nested_depth:06d}'[:6],
            railway_station_id=railway_station_id,
            region_id=region_id,
            is_archived=is_archived,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
async def delivery_rates_two_railway_station_ids(
    delivery_rates_railway_station_region_id: int,
    delivery_rates_railway_station_insert: Callable[..., Awaitable[int]],
) -> list[int]:
    first_id = await delivery_rates_railway_station_insert(
        name='pytest.delivery_rates.railway_station-1',
        region_id=delivery_rates_railway_station_region_id,
        esr_code='100001',
        is_archived=False,
    )
    second_id = await delivery_rates_railway_station_insert(
        name='pytest.delivery_rates.railway_station-2',
        region_id=delivery_rates_railway_station_region_id,
        esr_code='100002',
        is_archived=False,
    )
    return [first_id, second_id]


@pytest.fixture
async def delivery_rates_active_and_archived_railway_station_ids(
    delivery_rates_railway_station_region_id: int,
    delivery_rates_railway_station_insert: Callable[..., Awaitable[int]],
) -> list[int]:
    active_id = await delivery_rates_railway_station_insert(
        name='pytest.delivery_rates.railway_station-active',
        region_id=delivery_rates_railway_station_region_id,
        esr_code='100010',
        is_archived=False,
    )
    archived_id = await delivery_rates_railway_station_insert(
        name='pytest.delivery_rates.railway_station-archived',
        region_id=delivery_rates_railway_station_region_id,
        esr_code='100011',
        is_archived=True,
    )
    return [active_id, archived_id]


@pytest.fixture
def delivery_rates_uom_classifier_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        name: str,
        short_name: str,
        code: str,
        is_archived: bool = False,
    ) -> int:
        row = UOMClassifier(
            name=name,
            short_name=short_name,
            code=code,
            is_archived=is_archived,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
async def delivery_rates_vehicle_type_uom_ids(
    delivery_rates_uom_classifier_insert: Callable[..., Awaitable[int]],
) -> tuple[int, int]:
    volume_uom_id = await delivery_rates_uom_classifier_insert(
        name='Кубический метр',
        short_name='м3',
        code='m3',
    )
    lifting_capacity_uom_id = await delivery_rates_uom_classifier_insert(
        name='Тонна',
        short_name='т',
        code='t',
    )
    return volume_uom_id, lifting_capacity_uom_id


@pytest.fixture
def delivery_rates_vehicle_type_insert(
    db_session_in_active_transaction: AsyncSession,
    delivery_rates_vehicle_type_uom_ids: tuple[int, int],
) -> Callable[..., Awaitable[int]]:
    volume_uom_id, lifting_capacity_uom_id = delivery_rates_vehicle_type_uom_ids

    async def _insert(*, name: str, is_archived: bool = False) -> int:
        row = VehicleType(
            name=name,
            type=VehicleTypesEnum.AUTO,
            body_type=BodyTypesEnum.CLOSED,
            lifting_capacity_type=LiftingCapacityTypesEnum.TO_5_TONS,
            volume=Decimal('10.00'),
            volume_uom_id=volume_uom_id,
            lifting_capacity=Decimal('5.00'),
            lifting_capacity_uom_id=lifting_capacity_uom_id,
            is_allowed_for_delivery=True,
            is_allowed_for_pickup=True,
            is_connected_to_eshop=False,
            is_auto_suggest_for_selection=False,
            is_auto_invoicing_allowed=False,
            is_manipulator=False,
            length=Decimal('5.00'),
            width=Decimal('2.00'),
            height=Decimal('2.00'),
            is_archived=is_archived,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
async def delivery_rates_two_vehicle_type_ids(
    delivery_rates_vehicle_type_insert: Callable[..., Awaitable[int]],
) -> list[int]:
    first_id = await delivery_rates_vehicle_type_insert(
        name='pytest.delivery_rates.vehicle_type-1',
        is_archived=False,
    )
    second_id = await delivery_rates_vehicle_type_insert(
        name='pytest.delivery_rates.vehicle_type-2',
        is_archived=False,
    )
    return [first_id, second_id]


@pytest.fixture
async def delivery_rates_active_and_archived_vehicle_type_ids(
    delivery_rates_vehicle_type_insert: Callable[..., Awaitable[int]],
) -> list[int]:
    active_id = await delivery_rates_vehicle_type_insert(
        name='pytest.delivery_rates.vehicle_type-active',
        is_archived=False,
    )
    archived_id = await delivery_rates_vehicle_type_insert(
        name='pytest.delivery_rates.vehicle_type-archived',
        is_archived=True,
    )
    return [active_id, archived_id]


@pytest.fixture
def delivery_rates_product_group_parent_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(*, name: str) -> int:
        row = ProductGroupParent(
            name=name,
            nested_depth=1,
            parent_id=None,
            is_archived=False,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def delivery_rates_product_group_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(*, name: str, parent_id: int, is_archived: bool = False) -> int:
        row = ProductGroup(
            name=name,
            is_all_products_required=False,
            parent_id=parent_id,
            is_external=False,
            is_archived=is_archived,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
async def delivery_rates_two_product_group_ids(
    delivery_rates_product_group_parent_insert: Callable[..., Awaitable[int]],
    delivery_rates_product_group_insert: Callable[..., Awaitable[int]],
) -> list[int]:
    first_parent_id = await delivery_rates_product_group_parent_insert(
        name='pytest.delivery_rates.product_group_parent-1',
    )
    second_parent_id = await delivery_rates_product_group_parent_insert(
        name='pytest.delivery_rates.product_group_parent-2',
    )
    first_id = await delivery_rates_product_group_insert(
        name='pytest.delivery_rates.product_group-1',
        parent_id=first_parent_id,
        is_archived=False,
    )
    second_id = await delivery_rates_product_group_insert(
        name='pytest.delivery_rates.product_group-2',
        parent_id=second_parent_id,
        is_archived=False,
    )
    return [first_id, second_id]


@pytest.fixture
async def delivery_rates_active_and_archived_product_group_ids(
    delivery_rates_product_group_parent_insert: Callable[..., Awaitable[int]],
    delivery_rates_product_group_insert: Callable[..., Awaitable[int]],
) -> list[int]:
    active_parent_id = await delivery_rates_product_group_parent_insert(
        name='pytest.delivery_rates.product_group_parent-active',
    )
    archived_parent_id = await delivery_rates_product_group_parent_insert(
        name='pytest.delivery_rates.product_group_parent-archived',
    )
    active_id = await delivery_rates_product_group_insert(
        name='pytest.delivery_rates.product_group-active',
        parent_id=active_parent_id,
        is_archived=False,
    )
    archived_id = await delivery_rates_product_group_insert(
        name='pytest.delivery_rates.product_group-archived',
        parent_id=archived_parent_id,
        is_archived=True,
    )
    return [active_id, archived_id]


@pytest.fixture
def delivery_rates_tariffication_user_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(*, email: str) -> int:
        row = TarifficationUser(email=email)
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def delivery_rates_responsible_person_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        full_name: str,
        email: str,
        oks_id: int,
        division_id: int,
        user_id: int | None = None,
    ) -> int:
        row = ResponsiblePerson(
            full_name=full_name,
            email=email,
            oks_id=oks_id,
            division_id=division_id,
            user_id=user_id,
            is_archived=False,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def delivery_rates_oks_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(*, name: str) -> int:
        row = OKS(
            name=name,
            start_time_daily_shipment=dt.time(8, 0, tzinfo=dt.UTC),
            end_time_daily_shipment=dt.time(20, 0, tzinfo=dt.UTC),
            is_night_shipment_allowed=False,
            is_time_in_hours=True,
            is_archived=False,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def delivery_rates_division_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(*, name: str, oks_id: int | None = None) -> int:
        row = Division(
            name=name,
            production_division_id=None,
            oks_id=oks_id,
            region_id=None,
            railway_station_id=None,
            is_archived=False,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
async def delivery_rates_user_id(
    delivery_rates_tariffication_user_insert: Callable[..., Awaitable[int]],
    delivery_rates_oks_insert: Callable[..., Awaitable[int]],
    delivery_rates_division_insert: Callable[..., Awaitable[int]],
    delivery_rates_responsible_person_insert: Callable[..., Awaitable[int]],
) -> int:
    user_id = await delivery_rates_tariffication_user_insert(email='pytest.delivery_rates.user@example.com')
    oks_id = await delivery_rates_oks_insert(name='pytest.delivery_rates.oks')
    division_id = await delivery_rates_division_insert(
        name='pytest.delivery_rates.division',
        oks_id=oks_id,
    )
    await delivery_rates_responsible_person_insert(
        full_name='pytest.delivery_rates.responsible_person',
        email='pytest.delivery_rates@example.com',
        oks_id=oks_id,
        division_id=division_id,
        user_id=user_id,
    )
    return user_id


@pytest.fixture
async def delivery_rates_user_id_without_responsible_person(
    delivery_rates_tariffication_user_insert: Callable[..., Awaitable[int]],
) -> int:
    return await delivery_rates_tariffication_user_insert(
        email='pytest.delivery_rates.user_without_responsible_person@example.com',
    )


@pytest.fixture
async def delivery_rates_existing_delivery_rate_id(
    delivery_rates_repo: DeliveryRatesAlchemyRepo,
    delivery_rates_create_seed: DeliveryRatesCreateSeed,
    delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
) -> int:
    create_dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed)
    create_result = await delivery_rates_repo.create(dto=create_dto)
    return create_result.id


@pytest.fixture
async def delivery_rates_create_seed(
    delivery_rates_user_id: int,
    delivery_rates_two_region_ids: list[int],
    delivery_rates_two_railway_station_ids: list[int],
    delivery_rates_two_vehicle_type_ids: list[int],
    delivery_rates_two_product_group_ids: list[int],
) -> DeliveryRatesCreateSeed:
    return DeliveryRatesCreateSeed(
        user_id=delivery_rates_user_id,
        region_ids=delivery_rates_two_region_ids,
        railway_station_ids=delivery_rates_two_railway_station_ids,
        vehicle_type_ids=delivery_rates_two_vehicle_type_ids,
        product_group_ids=delivery_rates_two_product_group_ids,
    )


@pytest.fixture
def delivery_rates_direction_cost_repo_dto_factory() -> Callable[..., DirectionCostRepoDTO]:
    def _factory(
        *,
        region_id: int | None = None,
        railway_station_id: int | None = None,
        vehicle_type_ids: tuple[int, ...] = (1,),
        product_group_ids: tuple[int, ...] = (),
        customer_delivery_cost: Decimal = Decimal('100.00'),
        expeditor_delivery_cost: Decimal = Decimal('80.00'),
        vat: VATEnum = VATEnum.VAT_TWENTY_TWO,
        gross_weight: GrossWeightTypesEnum = GrossWeightTypesEnum.UP_TO_5_TONS,
        search_time: Decimal = Decimal('1.00'),
        delivery_time: Decimal = Decimal('2.00'),
    ) -> DirectionCostRepoDTO:
        return DirectionCostRepoDTO(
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
def delivery_rates_create_repo_input_factory(
    delivery_rates_direction_cost_repo_dto_factory: Callable[..., DirectionCostRepoDTO],
) -> Callable[..., CreateDeliveryRateRepoInput]:
    def _factory(
        seed: DeliveryRatesCreateSeed,
        *,
        region_ids: list[int] | tuple[int, ...] | None = None,
        railway_station_ids: list[int] | tuple[int, ...] | None = None,
        direction_costs: list[DirectionCostRepoDTO] | tuple[DirectionCostRepoDTO, ...] | None = None,
        user_id: int | None = None,
        period_start_at: dt.datetime | None = None,
        period_end_at: dt.datetime | None = None,
        time_control_type: TimeControlTypesEnum = TimeControlTypesEnum.VIOLATION_WARNINGS,
        delivery_rule: DeliveryRulesEnum = DeliveryRulesEnum.DEFAULT,
        transportation_type: TransportationTypesEnum = TransportationTypesEnum.AUTO,
        currency: CurrencyEnum = CurrencyEnum.RUB,
        is_sum_with_vat: bool = True,
        is_time_in_hours: bool = True,
        comment: str | None = DELIVERY_RATES_TEST_COMMENT,
    ) -> CreateDeliveryRateRepoInput:
        if direction_costs is None:
            direction_costs = (
                delivery_rates_direction_cost_repo_dto_factory(
                    region_id=seed.region_ids[0],
                    railway_station_id=None,
                    vehicle_type_ids=(seed.vehicle_type_ids[0],),
                    product_group_ids=(seed.product_group_ids[0],),
                ),
                delivery_rates_direction_cost_repo_dto_factory(
                    region_id=None,
                    railway_station_id=seed.railway_station_ids[1],
                    vehicle_type_ids=(seed.vehicle_type_ids[1],),
                    product_group_ids=(seed.product_group_ids[1],),
                ),
            )
        return CreateDeliveryRateRepoInput(
            user_id=seed.user_id if user_id is None else user_id,
            railway_station_ids=tuple(seed.railway_station_ids if railway_station_ids is None else railway_station_ids),
            region_ids=tuple(seed.region_ids if region_ids is None else region_ids),
            period_start_at=period_start_at if period_start_at is not None else DELIVERY_RATES_TEST_PERIOD_START_AT,
            period_end_at=period_end_at if period_end_at is not None else DELIVERY_RATES_TEST_PERIOD_END_AT,
            time_control_type=time_control_type,
            delivery_rule=delivery_rule,
            transportation_type=transportation_type,
            currency=currency,
            is_sum_with_vat=is_sum_with_vat,
            is_time_in_hours=is_time_in_hours,
            direction_costs=tuple(direction_costs),
            comment=comment,
        )

    return _factory


@pytest.fixture
def delivery_rates_update_repo_input_factory(
    delivery_rates_direction_cost_repo_dto_factory: Callable[..., DirectionCostRepoDTO],
) -> Callable[..., UpdateDeliveryRateRepoInput]:
    def _factory(
        seed: DeliveryRatesCreateSeed,
        delivery_rate_id: int,
        *,
        region_ids: list[int] | tuple[int, ...] | None = None,
        railway_station_ids: list[int] | tuple[int, ...] | None = None,
        direction_costs: list[DirectionCostRepoDTO] | tuple[DirectionCostRepoDTO, ...] | None = None,
        period_start_at: dt.datetime | None = None,
        period_end_at: dt.datetime | None = None,
        time_control_type: TimeControlTypesEnum = TimeControlTypesEnum.VIOLATION_WARNINGS,
        delivery_rule: DeliveryRulesEnum = DeliveryRulesEnum.DEFAULT,
        transportation_type: TransportationTypesEnum = TransportationTypesEnum.AUTO,
        currency: CurrencyEnum = CurrencyEnum.RUB,
        is_sum_with_vat: bool = False,
        is_time_in_hours: bool = False,
        comment: str | None = DELIVERY_RATES_TEST_UPDATE_COMMENT,
    ) -> UpdateDeliveryRateRepoInput:
        if direction_costs is None:
            direction_costs = (
                delivery_rates_direction_cost_repo_dto_factory(
                    region_id=seed.region_ids[0],
                    railway_station_id=None,
                    vehicle_type_ids=(seed.vehicle_type_ids[0],),
                    product_group_ids=(seed.product_group_ids[0],),
                ),
                delivery_rates_direction_cost_repo_dto_factory(
                    region_id=None,
                    railway_station_id=seed.railway_station_ids[1],
                    vehicle_type_ids=(seed.vehicle_type_ids[1],),
                    product_group_ids=(seed.product_group_ids[1],),
                ),
            )
        return UpdateDeliveryRateRepoInput(
            id=delivery_rate_id,
            railway_station_ids=tuple(seed.railway_station_ids if railway_station_ids is None else railway_station_ids),
            region_ids=tuple(seed.region_ids if region_ids is None else region_ids),
            period_start_at=period_start_at
            if period_start_at is not None
            else DELIVERY_RATES_TEST_UPDATE_PERIOD_START_AT,
            period_end_at=period_end_at if period_end_at is not None else DELIVERY_RATES_TEST_UPDATE_PERIOD_END_AT,
            time_control_type=time_control_type,
            delivery_rule=delivery_rule,
            transportation_type=transportation_type,
            currency=currency,
            is_sum_with_vat=is_sum_with_vat,
            is_time_in_hours=is_time_in_hours,
            direction_costs=tuple(direction_costs),
            comment=comment,
        )

    return _factory


@pytest.fixture
async def delivery_rates_responsible_person_id(
    delivery_rates_user_id: int,
    db_session_in_active_transaction: AsyncSession,
) -> int:
    responsible_person_id = await db_session_in_active_transaction.scalar(
        select(ResponsiblePerson.id).where(
            ResponsiblePerson.user_id == delivery_rates_user_id,
            ResponsiblePerson.is_archived.is_(False),
        ),
    )
    assert responsible_person_id is not None
    return responsible_person_id


@pytest.fixture
def delivery_rates_delivery_rate_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        responsible_person_id: int,
        status: StatusesEnum = StatusesEnum.DRAFT,
        period_start_at: dt.datetime | None = None,
        period_end_at: dt.datetime | None = DELIVERY_RATES_TEST_PERIOD_END_AT,
    ) -> int:
        row = DeliveryRate(
            status=status,
            period_start_at=period_start_at or DELIVERY_RATES_TEST_PERIOD_START_AT,
            period_end_at=period_end_at,
            transportation_type=TransportationTypesEnum.AUTO,
            delivery_rule=DeliveryRulesEnum.DEFAULT,
            time_control_type=TimeControlTypesEnum.VIOLATION_WARNINGS,
            currency=CurrencyEnum.RUB,
            responsible_person_id=responsible_person_id,
            is_time_in_hours=True,
            comment='pytest.delivery_rates.expire',
            is_sum_include_vat=True,
            is_external=False,
            guid=uuid.uuid4(),
            loading_places_view=None,
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def delivery_rates_expire_past_period_end_at() -> dt.datetime:
    return DELIVERY_RATES_TEST_EXPIRE_PAST_PERIOD_END_AT


@pytest.fixture
def delivery_rates_expire_future_period_end_at() -> dt.datetime:
    return DELIVERY_RATES_TEST_EXPIRE_FUTURE_PERIOD_END_AT


@pytest.fixture
def delivery_rates_change_status_repo_input_factory() -> Callable[..., ChangeDeliveryRateStatusRepoInput]:
    def _factory(
        delivery_rate_id: int,
        *,
        status: StatusesEnum = StatusesEnum.ACTIVE,
    ) -> ChangeDeliveryRateStatusRepoInput:
        return ChangeDeliveryRateStatusRepoInput(
            id=delivery_rate_id,
            status=status,
        )

    return _factory
