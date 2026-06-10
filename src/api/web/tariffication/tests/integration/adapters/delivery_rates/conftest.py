from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

from src.api.web.tariffication.application.repo_dto.delivery_rates import GetDeliveryRatesRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.adapters.db.models.delivery_rates import DeliveryRate, m2m_delivery_rate_region
from src.tariffication.adapters.db.models.reference_books import OKS, Division, Region
from src.tariffication.adapters.db.models.users import ResponsiblePerson
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    RegionTypesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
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
    async def _factory(*, name: str = 'Московская область', is_archived: bool = False) -> Region:
        obj = Region(
            name=name,
            nested_depth=0,
            guid=uuid4(),
            type=RegionTypesEnum.REGION,
            latitude='55.0',
            longitude='37.0',
            is_archived=is_archived,
        )
        db_session_in_active_transaction.add(obj)
        await db_session_in_active_transaction.flush()
        return obj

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
