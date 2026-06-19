from __future__ import annotations

import datetime as dt
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

from src.api.web.tariffication.application.repo_dto.delivery_rates import (
    GetDeliveryRateRepoInput,
    GetDeliveryRatesRepoInput,
    SuggestDirectionCostsRepoInput,
)
from src.shared_kernel.application.dto import PeriodDTO
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.enums import VATEnum
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.adapters.db.models.delivery_rates import (
    DeliveryRate,
    DirectionCost,
    m2m_delivery_rate_railway_station,
    m2m_delivery_rate_region,
    m2m_product_group_direction_cost,
    m2m_vehicle_type_direction_cost,
)
from src.tariffication.adapters.db.models.reference_books import (
    OKS,
    Division,
    ProductGroup,
    RailwayStation,
    Region,
    UOMClassifier,
    VehicleType,
)
from src.tariffication.adapters.db.models.users import ResponsiblePerson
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


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture
def create_oks(db_session_in_active_transaction: AsyncSession):
    async def _factory(*, name: str = 'Тестовый ОКС') -> OKS:
        obj = OKS(
            name=name,
            start_time_daily_shipment=dt.time(8, 0, tzinfo=dt.UTC),
            end_time_daily_shipment=dt.time(20, 0, tzinfo=dt.UTC),
            is_night_shipment_allowed=False,
            is_time_in_hours=True,
            guid=uuid4(),
            is_archived=False,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def create_division(db_session_in_active_transaction: AsyncSession, create_oks):
    async def _factory(*, name: str = 'Склад Техно') -> Division:
        oks = await create_oks()
        obj = Division(
            name=name,
            oks_id=oks.id,
            guid=uuid4(),
            is_archived=False,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def create_responsible_person(db_session_in_active_transaction: AsyncSession, create_division):
    async def _factory(
        *,
        full_name: str = 'Иванов Иван',
        division: Division | None = None,
        email: str | None = None,
    ) -> ResponsiblePerson:
        division_obj = division or await create_division()
        obj = ResponsiblePerson(
            full_name=full_name,
            oks_id=division_obj.oks_id,
            division_id=division_obj.id,
            email=email or f'{uuid4()}@example.com',
            guid=uuid4(),
            is_archived=False,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def create_region(db_session_in_active_transaction: AsyncSession):
    async def _factory(
        *,
        name: str = 'Московская область',
        region_type: RegionTypesEnum = RegionTypesEnum.REGION,
        parent: Region | None = None,
        is_archived: bool = False,
    ) -> Region:
        obj = Region(
            name=name,
            nested_depth=0,
            guid=uuid4(),
            type=region_type,
            latitude='55.0',
            longitude='37.0',
            region_id=parent.id if parent else None,
            is_archived=is_archived,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def create_uom_classifier(db_session_in_active_transaction: AsyncSession):
    async def _factory(
        *,
        name: str = 'Кубический метр',
        short_name: str = 'м3',
        code: str = 'm3',
        is_archived: bool = False,
    ) -> UOMClassifier:
        obj = UOMClassifier(
            name=name,
            short_name=short_name,
            code=code,
            guid=uuid4(),
            is_archived=is_archived,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def create_vehicle_type(db_session_in_active_transaction: AsyncSession, create_uom_classifier):
    async def _factory(*, name: str = '5т тент 90м3') -> VehicleType:
        volume_uom = await create_uom_classifier(short_name='м3', code='m3')
        lifting_capacity_uom = await create_uom_classifier(name='Тонна', short_name='т', code='t')
        obj = VehicleType(
            name=name,
            type=VehicleTypesEnum.AUTO,
            body_type=BodyTypesEnum.CURTAIN,
            lifting_capacity_type=LiftingCapacityTypesEnum.TO_5_TONS,
            volume=Decimal('90'),
            volume_uom_id=volume_uom.id,
            lifting_capacity=Decimal('5'),
            lifting_capacity_uom_id=lifting_capacity_uom.id,
            is_allowed_for_delivery=True,
            is_allowed_for_pickup=True,
            is_connected_to_eshop=False,
            is_auto_suggest_for_selection=False,
            is_auto_invoicing_allowed=False,
            is_manipulator=False,
            length=Decimal('1'),
            width=Decimal('1'),
            height=Decimal('1'),
            guid=uuid4(),
            is_archived=False,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def create_product_group(db_session_in_active_transaction: AsyncSession):
    async def _factory(*, name: str = 'XPS') -> ProductGroup:
        obj = ProductGroup(
            name=name,
            guid=uuid4(),
            is_all_products_required=True,
            is_archived=False,
            is_external=False,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def create_railway_station(db_session_in_active_transaction: AsyncSession):
    async def _factory(*, name: str = 'Станция Рязань', region: Region) -> RailwayStation:
        obj = RailwayStation(
            name=name,
            esr_code='123456',
            region_id=region.id,
            nested_depth=0,
            guid=uuid4(),
            is_archived=False,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def create_direction_cost(db_session_in_active_transaction: AsyncSession):
    async def _factory(
        *,
        delivery_rate: DeliveryRate,
        vehicle_type: VehicleType,
        region: Region | None = None,
        railway_station: RailwayStation | None = None,
        product_groups: list[ProductGroup] | None = None,
        customer_delivery_cost: Decimal = Decimal('322.52'),
        expeditor_delivery_cost: Decimal = Decimal('300.00'),
        gross_weight: GrossWeightTypesEnum = GrossWeightTypesEnum.UP_TO_5_TONS,
        search_time: Decimal = Decimal('1.5'),
        delivery_time: Decimal = Decimal('2.5'),
    ) -> DirectionCost:
        obj = DirectionCost(
            delivery_rate_id=delivery_rate.id,
            region_id=region.id if region else None,
            railway_station_id=railway_station.id if railway_station else None,
            customer_delivery_cost=customer_delivery_cost,
            expeditor_delivery_cost=expeditor_delivery_cost,
            vat=VATEnum.VAT_TWENTY_TWO,
            gross_weight=gross_weight,
            search_time=search_time,
            delivery_time=delivery_time,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()

        await db_session_in_active_transaction.execute(
            m2m_vehicle_type_direction_cost.insert().values(
                direction_cost_id=obj.id,
                vehicle_type_id=vehicle_type.id,
            ),
        )

        for product_group in product_groups or []:
            await db_session_in_active_transaction.execute(
                m2m_product_group_direction_cost.insert().values(
                    direction_cost_id=obj.id,
                    product_group_id=product_group.id,
                ),
            )
        await db_session_in_active_transaction.flush()
        return obj

    return _factory


@pytest.fixture
def get_delivery_rate_repo_input():
    def _factory(*, id: int) -> GetDeliveryRateRepoInput:
        return GetDeliveryRateRepoInput(id=id)

    return _factory


@pytest.fixture
def create_delivery_rate(
    db_session_in_active_transaction: AsyncSession,
    create_responsible_person,
):
    async def _factory(
        *,
        status: StatusesEnum = StatusesEnum.ACTIVE,
        transportation_type: TransportationTypesEnum = TransportationTypesEnum.AUTO,
        period_start_at: dt.datetime | None = None,
        period_end_at: dt.datetime | None = None,
        currency: CurrencyEnum = CurrencyEnum.RUB,
        comment: str | None = 'Тестовый тариф',
        loading_places_view: str | None = 'Москва, СПб',
        responsible_person: ResponsiblePerson | None = None,
        loading_region: Region | None = None,
        loading_railway_station: RailwayStation | None = None,
    ) -> DeliveryRate:
        person = responsible_person or await create_responsible_person()
        now = dt.datetime.now(tz=dt.UTC)
        obj = DeliveryRate(
            status=status,
            period_start_at=period_start_at or now,
            period_end_at=period_end_at,
            transportation_type=transportation_type,
            delivery_rule=DeliveryRulesEnum.DEFAULT,
            time_control_type=TimeControlTypesEnum.VIOLATION_WARNINGS,
            currency=currency,
            responsible_person_id=person.id,
            is_time_in_hours=True,
            comment=comment,
            is_sum_include_vat=True,
            loading_places_view=loading_places_view,
            is_external=False,
            guid=uuid4(),
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()

        if loading_region is not None:
            await db_session_in_active_transaction.execute(
                m2m_delivery_rate_region.insert().values(
                    delivery_rate_id=obj.id,
                    region_id=loading_region.id,
                ),
            )
            await db_session_in_active_transaction.flush()

        if loading_railway_station is not None:
            await db_session_in_active_transaction.execute(
                m2m_delivery_rate_railway_station.insert().values(
                    delivery_rate_id=obj.id,
                    railway_station_id=loading_railway_station.id,
                ),
            )
            await db_session_in_active_transaction.flush()

        return obj

    return _factory


@pytest.fixture
def get_delivery_rates_repo_input():
    def _factory(
        *,
        search_str: str | None = None,
        date: dt.date | None = None,
        transportation_type: TransportationTypesEnum | None = None,
        responsible_person_id: int | None = None,
        currency: CurrencyEnum | None = None,
        loading_region_id: int | None = None,
        loading_railway_station_id: int | None = None,
        status: StatusesEnum | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields=None,
    ) -> GetDeliveryRatesRepoInput:
        return GetDeliveryRatesRepoInput(
            pagination=PageSizePagination(page=page, size=size),
            search_str=search_str,
            date=date,
            transportation_type=transportation_type,
            responsible_person_id=responsible_person_id,
            currency=currency,
            loading_region_id=loading_region_id,
            loading_railway_station_id=loading_railway_station_id,
            status=status,
            sort_fields=sort_fields,
        )

    return _factory


@pytest.fixture
def suggest_direction_costs_repo_input():
    def _factory(
        *,
        period_start_at: dt.datetime,
        period_end_at: dt.datetime,
        loading_region_ids: tuple[int, ...] = (),
        loading_railway_station_ids: tuple[int, ...] = (),
        vehicle_type_id: int | None = None,
        product_group_id: int | None = None,
    ) -> SuggestDirectionCostsRepoInput:
        return SuggestDirectionCostsRepoInput(
            period=PeriodDTO(start_at=period_start_at, end_at=period_end_at),
            loading_region_ids=loading_region_ids,
            loading_railway_station_ids=loading_railway_station_ids,
            vehicle_type_id=vehicle_type_id,
            product_group_id=product_group_id,
        )

    return _factory
