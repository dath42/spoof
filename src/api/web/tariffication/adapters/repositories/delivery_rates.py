from __future__ import annotations

import datetime as dt
from typing import ClassVar

from sqlalchemy import (
    BinaryExpression,
    exists,
    func,
    or_,
    select,
)
from sqlalchemy.orm import InstrumentedAttribute, contains_eager, load_only
from sqlalchemy.orm.strategy_options import _AbstractLoad

from src.api.web.tariffication.application.actions.get_delivery_rates.sorting_enum import DeliveryRateSortingEnum
from src.api.web.tariffication.application.repo_dto.delivery_rates import (
    DeliveryRateRepoOutputDTO,
    GetDeliveryRatesRepoInput,
    GetDeliveryRatesRepoOutput,
    ResponsiblePersonRepoOutputDTO,
)
from src.api.web.tariffication.application.repositories.delivery_rates import DeliveryRatesForReadAbstractRepo
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.delivery_rates import (
    DeliveryRate,
    m2m_delivery_rate_railway_station,
    m2m_delivery_rate_region,
)
from src.tariffication.adapters.db.models.reference_books import Division
from src.tariffication.adapters.db.models.users import ResponsiblePerson


class DeliveryRatesForReadAlchemyRepo(DeliveryRatesForReadAbstractRepo, AlchemyBaseRepo):
    _GET_DELIVERY_RATES_SORT_MAP: ClassVar[dict[DeliveryRateSortingEnum, InstrumentedAttribute]] = {
        DeliveryRateSortingEnum.ID: DeliveryRate.id,
        DeliveryRateSortingEnum.STATUS: DeliveryRate.status,
        DeliveryRateSortingEnum.CREATED_AT: DeliveryRate.created_at,
        DeliveryRateSortingEnum.TRANSPORTATION_TYPE: DeliveryRate.transportation_type,
        DeliveryRateSortingEnum.LOADING_PLACES: DeliveryRate.loading_places_view,
        DeliveryRateSortingEnum.PERIOD_START_AT: DeliveryRate.period_start_at,
        DeliveryRateSortingEnum.PERIOD_END_AT: DeliveryRate.period_end_at,
        DeliveryRateSortingEnum.CURRENCY: DeliveryRate.currency,
        DeliveryRateSortingEnum.COMMENT: DeliveryRate.comment,
        DeliveryRateSortingEnum.RESPONSIBLE_PERSON_FULL_NAME: ResponsiblePerson.full_name,
        DeliveryRateSortingEnum.RESPONSIBLE_PERSON_DIVISION: Division.name,
    }

    async def get_delivery_rates(self, repo_input: GetDeliveryRatesRepoInput) -> GetDeliveryRatesRepoOutput:
        async with self.session_manager.use_session() as session:
            base_stmt = (
                select(DeliveryRate)
                .join(DeliveryRate.responsible_person)
                .join(ResponsiblePerson.division)
                .where(*self._build_get_delivery_rates_filters(repo_input))
            )

            total_count = await session.scalar(select(func.count()).select_from(base_stmt.subquery()))

            order_exprs = alchemy_sorter(
                repo_input.sort_fields,
                DeliveryRatesForReadAlchemyRepo._GET_DELIVERY_RATES_SORT_MAP,
            )
            ordered_stmt = (
                base_stmt.order_by(*order_exprs) if order_exprs else base_stmt.order_by(DeliveryRate.id.asc())
            )
            stmt = alchemy_paginator(ordered_stmt, repo_input.pagination).options(
                *self._get_delivery_rates_load_options(),
            )

            delivery_rates = tuple(
                self._map_get_delivery_rates_item(delivery_rate) for delivery_rate in (await session.scalars(stmt))
            )

        return GetDeliveryRatesRepoOutput(delivery_rates=delivery_rates, total_count=total_count)

    @classmethod
    def _build_get_delivery_rates_filters(
        cls,
        repo_input: GetDeliveryRatesRepoInput,
    ) -> list[BinaryExpression[bool]]:
        filters = []

        if repo_input.date is not None:
            period_start, period_end = cls._get_delivery_rates_date_bounds(repo_input.date)
            filters.append(DeliveryRate.period_start_at <= period_end)
            filters.append(
                or_(
                    DeliveryRate.period_end_at.is_(None),
                    DeliveryRate.period_end_at >= period_start,
                ),
            )

        if repo_input.transportation_type is not None:
            filters.append(DeliveryRate.transportation_type == repo_input.transportation_type)

        if repo_input.responsible_person_id is not None:
            filters.append(DeliveryRate.responsible_person_id == repo_input.responsible_person_id)

        if repo_input.currency is not None:
            filters.append(DeliveryRate.currency == repo_input.currency)

        if repo_input.status is not None:
            filters.append(DeliveryRate.status == repo_input.status)

        if repo_input.loading_region_id is not None:
            filters.append(
                exists(
                    select(1).where(
                        m2m_delivery_rate_region.c.delivery_rate_id == DeliveryRate.id,
                        m2m_delivery_rate_region.c.region_id == repo_input.loading_region_id,
                    ),
                ),
            )

        if repo_input.loading_railway_station_id is not None:
            filters.append(
                exists(
                    select(1).where(
                        m2m_delivery_rate_railway_station.c.delivery_rate_id == DeliveryRate.id,
                        m2m_delivery_rate_railway_station.c.railway_station_id == repo_input.loading_railway_station_id,
                    ),
                ),
            )

        if repo_input.search_str:
            filters.append(DeliveryRate.comment.icontains(repo_input.search_str.strip(), autoescape=True))

        return filters

    @staticmethod
    def _get_delivery_rates_date_bounds(date: dt.date) -> tuple[dt.datetime, dt.datetime]:
        period_start = dt.datetime.combine(date, dt.time.min, tzinfo=dt.UTC)
        period_end = dt.datetime.combine(date, dt.time.max, tzinfo=dt.UTC)
        return period_start, period_end

    @staticmethod
    def _get_delivery_rates_load_options() -> tuple[_AbstractLoad, _AbstractLoad, _AbstractLoad]:
        return (
            load_only(
                DeliveryRate.id,
                DeliveryRate.status,
                DeliveryRate.created_at,
                DeliveryRate.transportation_type,
                DeliveryRate.loading_places_view,
                DeliveryRate.period_start_at,
                DeliveryRate.period_end_at,
                DeliveryRate.currency,
                DeliveryRate.comment,
                DeliveryRate.responsible_person_id,
            ),
            contains_eager(DeliveryRate.responsible_person).load_only(
                ResponsiblePerson.id,
                ResponsiblePerson.full_name,
            ),
            contains_eager(DeliveryRate.responsible_person)
            .contains_eager(ResponsiblePerson.division)
            .load_only(
                Division.name,
            ),
        )

    @staticmethod
    def _map_get_delivery_rates_item(delivery_rate: DeliveryRate) -> DeliveryRateRepoOutputDTO:
        responsible_person = delivery_rate.responsible_person
        return DeliveryRateRepoOutputDTO(
            id=delivery_rate.id,
            status=delivery_rate.status,
            created_at=delivery_rate.created_at,
            transportation_type=delivery_rate.transportation_type,
            loading_places=delivery_rate.loading_places_view or '',
            period_start_at=delivery_rate.period_start_at,
            period_end_at=delivery_rate.period_end_at,
            currency=delivery_rate.currency,
            comment=delivery_rate.comment,
            responsible_person=ResponsiblePersonRepoOutputDTO(
                id=responsible_person.id,
                full_name=responsible_person.full_name,
                division=responsible_person.division.name if responsible_person.division else None,
            ),
        )


class DeliveryRatesForReadInMemoryRepo(DeliveryRatesForReadAbstractRepo):
    _GET_DELIVERY_RATES_DTO_SORT_ATTR: ClassVar[dict[DeliveryRateSortingEnum, str]] = {
        DeliveryRateSortingEnum.ID: 'id',
        DeliveryRateSortingEnum.STATUS: 'status',
        DeliveryRateSortingEnum.CREATED_AT: 'created_at',
        DeliveryRateSortingEnum.TRANSPORTATION_TYPE: 'transportation_type',
        DeliveryRateSortingEnum.LOADING_PLACES: 'loading_places',
        DeliveryRateSortingEnum.PERIOD_START_AT: 'period_start_at',
        DeliveryRateSortingEnum.PERIOD_END_AT: 'period_end_at',
        DeliveryRateSortingEnum.CURRENCY: 'currency',
        DeliveryRateSortingEnum.COMMENT: 'comment',
        DeliveryRateSortingEnum.RESPONSIBLE_PERSON_FULL_NAME: 'responsible_person_full_name',
        DeliveryRateSortingEnum.RESPONSIBLE_PERSON_DIVISION: 'responsible_person_division',
    }

    def __init__(self):
        super().__init__()
        self.delivery_rates: list[DeliveryRateRepoOutputDTO] = []

    async def get_delivery_rates(self, repo_input: GetDeliveryRatesRepoInput) -> GetDeliveryRatesRepoOutput:
        search_value = repo_input.search_str.lower() if repo_input.search_str else None
        filtered = [
            rate
            for rate in self.delivery_rates
            if self._matches_get_delivery_rates_filters(rate, repo_input, search_value)
        ]
        sorted_rates = self._sort_get_delivery_rates(filtered, repo_input.sort_fields)
        total_count = len(sorted_rates)
        paginated = tuple(self._paginate_get_delivery_rates(sorted_rates, repo_input.pagination))
        return GetDeliveryRatesRepoOutput(delivery_rates=paginated, total_count=total_count)

    @classmethod
    def _matches_get_delivery_rates_filters(
        cls,
        rate: DeliveryRateRepoOutputDTO,
        repo_input: GetDeliveryRatesRepoInput,
        search_value: str | None,
    ) -> bool:
        if repo_input.date is not None:
            period_start, period_end = cls._get_delivery_rates_date_bounds(repo_input.date)
            if rate.period_start_at > period_end:
                return False
            if rate.period_end_at is not None and rate.period_end_at < period_start:
                return False

        if repo_input.transportation_type is not None and rate.transportation_type != repo_input.transportation_type:
            return False

        if (
            repo_input.responsible_person_id is not None
            and rate.responsible_person.id != repo_input.responsible_person_id
        ):
            return False

        if repo_input.currency is not None and rate.currency != repo_input.currency:
            return False

        if repo_input.status is not None and rate.status != repo_input.status:
            return False

        if repo_input.loading_region_id is not None and repo_input.loading_region_id not in rate.loading_region_ids:
            return False

        if (
            repo_input.loading_railway_station_id is not None
            and repo_input.loading_railway_station_id not in rate.loading_railway_station_ids
        ):
            return False

        if search_value:
            comment = (rate.comment or '').lower()
            if search_value not in comment:
                return False

        return True

    @classmethod
    def _sort_get_delivery_rates(
        cls,
        delivery_rates: list[DeliveryRateRepoOutputDTO],
        sort_fields: tuple[DeliveryRateSortingEnum, ...] | None,
    ) -> list[DeliveryRateRepoOutputDTO]:
        if not sort_fields:
            return sorted(delivery_rates, key=lambda item: item.id)

        def sort_key(item: DeliveryRateRepoOutputDTO, attr_name: str):
            if attr_name == 'responsible_person_full_name':
                return item.responsible_person.full_name
            if attr_name == 'responsible_person_division':
                return item.responsible_person.division or ''
            return getattr(item, attr_name)

        sorted_rates = list(delivery_rates)
        for sort_field in reversed(sort_fields):
            original = type(sort_field)(sort_field.original_value)
            attr_name = DeliveryRatesForReadInMemoryRepo._GET_DELIVERY_RATES_DTO_SORT_ATTR[original]
            reverse = sort_field.is_descending or False
            sorted_rates.sort(key=lambda item, name=attr_name: sort_key(item, name), reverse=reverse)
        return sorted_rates

    @staticmethod
    def _paginate_get_delivery_rates(
        delivery_rates: list[DeliveryRateRepoOutputDTO],
        pagination: PageSizePagination,
    ) -> list[DeliveryRateRepoOutputDTO]:
        start = pagination.size * (pagination.page - 1)
        return delivery_rates[start : start + pagination.size]

    @staticmethod
    def _get_delivery_rates_date_bounds(date: dt.date) -> tuple[dt.datetime, dt.datetime]:
        period_start = dt.datetime.combine(date, dt.time.min, tzinfo=dt.UTC)
        period_end = dt.datetime.combine(date, dt.time.max, tzinfo=dt.UTC)
        return period_start, period_end
