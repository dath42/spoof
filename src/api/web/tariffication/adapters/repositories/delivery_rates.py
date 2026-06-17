from __future__ import annotations

import datetime as dt
from typing import ClassVar

from sqlalchemy import (
    BinaryExpression,
    exists,
    func,
    literal,
    or_,
    select,
    union_all,
)
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import InstrumentedAttribute, contains_eager, load_only, noload
from sqlalchemy.orm.strategy_options import _AbstractLoad

from src.api.web.tariffication.application.actions.get_delivery_rates.sorting_enum import DeliveryRateSortingEnum
from src.api.web.tariffication.application.repo_dto.delivery_rates import (
    DeliveryRateRepoOutputDTO,
    DirectionCostProductGroupRepoOutputDTO,
    DirectionCostRepoOutputDTO,
    DirectionCostVehicleTypeRepoOutputDTO,
    GetDeliveryRateRepoInput,
    GetDeliveryRateRepoOutput,
    GetDeliveryRatesRepoInput,
    GetDeliveryRatesRepoOutput,
    LoadingPlaceRepoOutputDTO,
    ResponsiblePersonRepoOutputDTO,
    SuggestDirectionCostsRepoInput,
    SuggestDirectionCostsRepoOutput,
)
from src.api.web.tariffication.application.repositories.delivery_rates import DeliveryRatesForReadAbstractRepo
from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.delivery_rates import (
    DeliveryRate,
    DirectionCost,
    m2m_delivery_rate_railway_station,
    m2m_delivery_rate_region,
    m2m_product_group_direction_cost,
    m2m_vehicle_type_direction_cost,
)
from src.tariffication.adapters.db.models.reference_books import (
    Division,
    ProductGroup,
    RailwayStation,
    Region,
    VehicleType,
)
from src.tariffication.adapters.db.models.users import ResponsiblePerson
from src.tariffication.domain.enums import RegionTypesEnum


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

    async def get_delivery_rate(self, repo_input: GetDeliveryRateRepoInput) -> GetDeliveryRateRepoOutput:
        async with self.session_manager.use_session() as session:
            delivery_rate = await self._fetch_delivery_rate(session=session, delivery_rate_id=repo_input.id)
            loading_places = await self._fetch_delivery_rate_loading_places(
                session=session,
                delivery_rate_id=repo_input.id,
            )
            direction_costs = await self._fetch_delivery_rate_direction_costs(
                session=session,
                delivery_rate_id=repo_input.id,
            )

        return self._map_get_delivery_rate(
            delivery_rate=delivery_rate,
            loading_places=loading_places,
            direction_costs=direction_costs,
        )

    async def suggest_direction_costs(
        self,
        repo_input: SuggestDirectionCostsRepoInput,
    ) -> SuggestDirectionCostsRepoOutput:
        async with self.session_manager.use_session() as session:
            direction_costs_stmt = (
                select(DirectionCost)
                .join(DirectionCost.delivery_rate)
                .where(*self._build_suggest_direction_costs_filters(repo_input))
                .order_by(DirectionCost.id.asc())
                .options(
                    load_only(
                        DirectionCost.id,
                        DirectionCost.region_id,
                        DirectionCost.railway_station_id,
                        DirectionCost.customer_delivery_cost,
                        DirectionCost.expeditor_delivery_cost,
                        DirectionCost.vat,
                        DirectionCost.gross_weight,
                        DirectionCost.search_time,
                        DirectionCost.delivery_time,
                    ),
                    noload(DirectionCost.delivery_rate),
                )
            )
            direction_costs = tuple(await session.scalars(direction_costs_stmt))
            mapped_direction_costs = await self._build_direction_cost_repo_outputs(
                session=session,
                direction_costs=direction_costs,
            )

        return SuggestDirectionCostsRepoOutput(direction_costs=mapped_direction_costs)

    @staticmethod
    async def _fetch_delivery_rate(session, delivery_rate_id: int) -> DeliveryRate:
        stmt = (
            select(DeliveryRate)
            .where(DeliveryRate.id == delivery_rate_id)
            .join(DeliveryRate.responsible_person)
            .join(ResponsiblePerson.division)
            .options(
                load_only(
                    DeliveryRate.id,
                    DeliveryRate.period_start_at,
                    DeliveryRate.period_end_at,
                    DeliveryRate.time_control_type,
                    DeliveryRate.delivery_rule,
                    DeliveryRate.transportation_type,
                    DeliveryRate.currency,
                    DeliveryRate.is_sum_include_vat,
                    DeliveryRate.is_time_in_hours,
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
        )
        try:
            return (await session.scalars(stmt)).one()
        except NoResultFound as exc:
            raise NotFoundException(
                message=f'Тариф доставки id: {delivery_rate_id} не найден.',
                code='DELIVERY_RATE_NOT_FOUND',
            ) from exc

    @staticmethod
    async def _fetch_delivery_rate_loading_places(
        session,
        delivery_rate_id: int,
    ) -> tuple[LoadingPlaceRepoOutputDTO, ...]:
        regions_stmt = (
            select(
                Region.id,
                Region.name,
                literal(LoadingPlaceTypesEnum.REGION).label('place_type'),
            )
            .join(
                m2m_delivery_rate_region,
                m2m_delivery_rate_region.c.region_id == Region.id,
            )
            .where(m2m_delivery_rate_region.c.delivery_rate_id == delivery_rate_id)
        )
        railway_stations_stmt = (
            select(
                RailwayStation.id,
                RailwayStation.name,
                literal(LoadingPlaceTypesEnum.RAILWAY_STATION).label('place_type'),
            )
            .join(
                m2m_delivery_rate_railway_station,
                m2m_delivery_rate_railway_station.c.railway_station_id == RailwayStation.id,
            )
            .where(m2m_delivery_rate_railway_station.c.delivery_rate_id == delivery_rate_id)
        )
        stmt = union_all(regions_stmt, railway_stations_stmt)
        return tuple(
            LoadingPlaceRepoOutputDTO(
                id=row.id,
                name=row.name,
                type=row.place_type,
            )
            for row in (await session.execute(stmt)).all()
        )

    async def _fetch_delivery_rate_direction_costs(
        self,
        session,
        delivery_rate_id: int,
    ) -> tuple[DirectionCostRepoOutputDTO, ...]:
        direction_costs_stmt = (
            select(DirectionCost)
            .where(DirectionCost.delivery_rate_id == delivery_rate_id)
            .order_by(DirectionCost.id.asc())
            .options(
                load_only(
                    DirectionCost.id,
                    DirectionCost.region_id,
                    DirectionCost.railway_station_id,
                    DirectionCost.customer_delivery_cost,
                    DirectionCost.expeditor_delivery_cost,
                    DirectionCost.vat,
                    DirectionCost.gross_weight,
                    DirectionCost.search_time,
                    DirectionCost.delivery_time,
                ),
                noload(DirectionCost.region),
                noload(DirectionCost.railway_station),
                noload(DirectionCost.product_groups),
            )
        )
        direction_costs = tuple(await session.scalars(direction_costs_stmt))
        return await self._build_direction_cost_repo_outputs(session=session, direction_costs=direction_costs)

    async def _build_direction_cost_repo_outputs(
        self,
        session,
        direction_costs: tuple[DirectionCost, ...],
    ) -> tuple[DirectionCostRepoOutputDTO, ...]:
        if not direction_costs:
            return ()

        direction_cost_ids = tuple(direction_cost.id for direction_cost in direction_costs)
        railway_station_ids = {
            direction_cost.railway_station_id
            for direction_cost in direction_costs
            if direction_cost.railway_station_id is not None
        }

        product_groups_by_direction_cost_id = await self._fetch_direction_cost_product_groups(
            session=session,
            direction_cost_ids=direction_cost_ids,
        )
        vehicle_types_by_direction_cost_id = await self._fetch_direction_cost_vehicle_types(
            session=session,
            direction_cost_ids=direction_cost_ids,
        )
        railway_stations_by_id = await self._fetch_direction_cost_railway_stations(
            session=session,
            railway_station_ids=railway_station_ids,
        )
        regions_by_id = await self._fetch_regions_lookup(
            session=session,
            referenced_region_ids=self._collect_referenced_region_ids(
                direction_costs=direction_costs,
                railway_stations_by_id=railway_stations_by_id,
            ),
        )

        return tuple[DirectionCostRepoOutputDTO, ...](
            self._map_direction_cost(
                direction_cost=direction_cost,
                product_groups=product_groups_by_direction_cost_id.get(direction_cost.id, ()),
                vehicle_types=vehicle_types_by_direction_cost_id.get(direction_cost.id, ()),
                railway_station=railway_stations_by_id.get(direction_cost.railway_station_id),
                regions_by_id=regions_by_id,
            )
            for direction_cost in direction_costs
        )

    @staticmethod
    async def _fetch_direction_cost_product_groups(
        session,
        direction_cost_ids: tuple[int, ...],
    ) -> dict[int, tuple[DirectionCostProductGroupRepoOutputDTO, ...]]:
        stmt = (
            select(
                m2m_product_group_direction_cost.c.direction_cost_id,
                ProductGroup.id,
                ProductGroup.name,
            )
            .join(
                ProductGroup,
                ProductGroup.id == m2m_product_group_direction_cost.c.product_group_id,
            )
            .where(m2m_product_group_direction_cost.c.direction_cost_id.in_(direction_cost_ids))
            .order_by(ProductGroup.id.asc())
        )
        product_groups_by_direction_cost_id: dict[int, list[DirectionCostProductGroupRepoOutputDTO]] = {}
        for row in (await session.execute(stmt)).all():
            product_groups_by_direction_cost_id.setdefault(row.direction_cost_id, []).append(
                DirectionCostProductGroupRepoOutputDTO(
                    id=row.id,
                    name=row.name,
                ),
            )
        return {
            direction_cost_id: tuple(product_groups)
            for direction_cost_id, product_groups in product_groups_by_direction_cost_id.items()
        }

    @staticmethod
    async def _fetch_direction_cost_vehicle_types(
        session,
        direction_cost_ids: tuple[int, ...],
    ) -> dict[int, tuple[DirectionCostVehicleTypeRepoOutputDTO, ...]]:
        if not direction_cost_ids:
            return {}
        stmt = (
            select(
                m2m_vehicle_type_direction_cost.c.direction_cost_id,
                VehicleType.id,
                VehicleType.name,
            )
            .join(
                VehicleType,
                VehicleType.id == m2m_vehicle_type_direction_cost.c.vehicle_type_id,
            )
            .where(m2m_vehicle_type_direction_cost.c.direction_cost_id.in_(direction_cost_ids))
            .order_by(VehicleType.id.asc())
        )
        vehicle_types_by_direction_cost_id: dict[int, list[DirectionCostVehicleTypeRepoOutputDTO]] = {}
        for row in (await session.execute(stmt)).all():
            vehicle_types_by_direction_cost_id.setdefault(row.direction_cost_id, []).append(
                DirectionCostVehicleTypeRepoOutputDTO(
                    id=row.id,
                    name=row.name,
                ),
            )
        return {
            direction_cost_id: tuple(vehicle_types)
            for direction_cost_id, vehicle_types in vehicle_types_by_direction_cost_id.items()
        }

    @staticmethod
    async def _fetch_direction_cost_railway_stations(
        session,
        railway_station_ids: set[int],
    ) -> dict[int, tuple[int, str]]:
        if not railway_station_ids:
            return {}
        stmt = select(RailwayStation.id, RailwayStation.name, RailwayStation.region_id).where(
            RailwayStation.id.in_(railway_station_ids),
        )
        return {row.id: (row.region_id, row.name) for row in (await session.execute(stmt)).all()}

    @staticmethod
    def _collect_referenced_region_ids(
        direction_costs: tuple[DirectionCost, ...],
        railway_stations_by_id: dict[int, tuple[int, str]],
    ) -> set[int]:
        region_ids = {direction_cost.region_id for direction_cost in direction_costs if direction_cost.region_id}
        region_ids.update(region_id for region_id, _ in railway_stations_by_id.values())
        return region_ids

    @staticmethod
    async def _fetch_regions_lookup(
        session,
        referenced_region_ids: set[int],
    ) -> dict[int, tuple[str, RegionTypesEnum | None, int | None]]:
        parent_region_ids = select(Region.region_id).where(Region.region_id.isnot(None)).distinct()
        region_filters = [Region.id.in_(parent_region_ids)]
        if referenced_region_ids:
            region_filters.append(Region.id.in_(referenced_region_ids))

        rows = (
            await session.execute(
                select(Region.id, Region.name, Region.type, Region.region_id)
                .where(or_(*region_filters))
                .order_by(Region.id),
            )
        ).all()
        return {row.id: (row.name, row.type, row.region_id) for row in rows}

    @staticmethod
    def _resolve_region_name(
        region_id: int | None,
        regions_by_id: dict[int, tuple[str, RegionTypesEnum | None, int | None]],
    ) -> str:
        if region_id is None:
            return ''

        current_region_id = region_id
        visited_region_ids: set[int] = set()
        while current_region_id is not None and current_region_id not in visited_region_ids:
            visited_region_ids.add(current_region_id)
            region_data = regions_by_id.get(current_region_id)
            if region_data is None:
                return ''
            name, region_type, parent_region_id = region_data
            if region_type == RegionTypesEnum.REGION:
                return name
            current_region_id = parent_region_id
        return ''

    def _map_direction_cost(
        self,
        direction_cost: DirectionCost,
        product_groups: tuple[DirectionCostProductGroupRepoOutputDTO, ...],
        vehicle_types: tuple[DirectionCostVehicleTypeRepoOutputDTO, ...],
        railway_station: tuple[int, str] | None,
        regions_by_id: dict[int, tuple[str, RegionTypesEnum | None, int | None]],
    ) -> DirectionCostRepoOutputDTO:
        if direction_cost.region_id is not None:
            loading_place = LoadingPlaceRepoOutputDTO(
                id=direction_cost.region_id,
                name=regions_by_id.get(direction_cost.region_id, ('', None, None))[0],
                type=LoadingPlaceTypesEnum.REGION,
            )
            region_name = self._resolve_region_name(
                region_id=direction_cost.region_id,
                regions_by_id=regions_by_id,
            )
        else:
            railway_station_region_id, railway_station_name = railway_station or (None, '')
            loading_place = LoadingPlaceRepoOutputDTO(
                id=direction_cost.railway_station_id,
                name=railway_station_name,
                type=LoadingPlaceTypesEnum.RAILWAY_STATION,
            )
            region_name = self._resolve_region_name(
                region_id=railway_station_region_id,
                regions_by_id=regions_by_id,
            )

        return DirectionCostRepoOutputDTO(
            id=direction_cost.id,
            loading_place=loading_place,
            region=region_name,
            product_groups=product_groups,
            customer_delivery_cost=direction_cost.customer_delivery_cost,
            expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
            vat=direction_cost.vat,
            gross_weight=direction_cost.gross_weight or 0,
            search_time=direction_cost.search_time,
            delivery_time=direction_cost.delivery_time,
            vehicle_types=vehicle_types,
        )

    @staticmethod
    def _map_get_delivery_rate(
        delivery_rate: DeliveryRate,
        loading_places: tuple[LoadingPlaceRepoOutputDTO, ...],
        direction_costs: tuple[DirectionCostRepoOutputDTO, ...],
    ) -> GetDeliveryRateRepoOutput:
        responsible_person = delivery_rate.responsible_person
        return GetDeliveryRateRepoOutput(
            id=delivery_rate.id,
            loading_places=loading_places,
            period_start_at=delivery_rate.period_start_at,
            period_end_at=delivery_rate.period_end_at,
            time_control_type=delivery_rate.time_control_type,
            delivery_rule=delivery_rate.delivery_rule,
            transportation_type=delivery_rate.transportation_type,
            currency=delivery_rate.currency,
            is_sum_with_vat=bool(delivery_rate.is_sum_include_vat),
            is_time_in_hours=delivery_rate.is_time_in_hours,
            comment=delivery_rate.comment,
            direction_costs=direction_costs,
            responsible_person=ResponsiblePersonRepoOutputDTO(
                id=responsible_person.id,
                full_name=responsible_person.full_name,
                division=responsible_person.division.name if responsible_person.division else None,
            ),
        )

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
    def _build_suggest_direction_costs_filters(
        repo_input: SuggestDirectionCostsRepoInput,
    ) -> list[BinaryExpression[bool]]:
        filters = [
            DeliveryRate.period_start_at <= repo_input.period.end_at,
            or_(
                DeliveryRate.period_end_at.is_(None),
                DeliveryRate.period_end_at >= repo_input.period.start_at,
            ),
        ]

        if repo_input.loading_region_ids:
            filters.append(
                exists(
                    select(1).where(
                        m2m_delivery_rate_region.c.delivery_rate_id == DeliveryRate.id,
                        m2m_delivery_rate_region.c.region_id.in_(repo_input.loading_region_ids),
                    ),
                ),
            )

        if repo_input.loading_railway_station_ids:
            filters.append(
                exists(
                    select(1).where(
                        m2m_delivery_rate_railway_station.c.delivery_rate_id == DeliveryRate.id,
                        m2m_delivery_rate_railway_station.c.railway_station_id.in_(
                            repo_input.loading_railway_station_ids,
                        ),
                    ),
                ),
            )

        if repo_input.vehicle_type_id is not None:
            filters.append(
                exists(
                    select(1).where(
                        m2m_vehicle_type_direction_cost.c.direction_cost_id == DirectionCost.id,
                        m2m_vehicle_type_direction_cost.c.vehicle_type_id == repo_input.vehicle_type_id,
                    ),
                ),
            )

        if repo_input.product_group_id is not None:
            filters.append(
                exists(
                    select(1).where(
                        m2m_product_group_direction_cost.c.direction_cost_id == DirectionCost.id,
                        m2m_product_group_direction_cost.c.product_group_id == repo_input.product_group_id,
                    ),
                ),
            )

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
        self.delivery_rate_details: list[GetDeliveryRateRepoOutput] = []

    async def get_delivery_rate(self, repo_input: GetDeliveryRateRepoInput) -> GetDeliveryRateRepoOutput:
        try:
            return next(
                delivery_rate for delivery_rate in self.delivery_rate_details if delivery_rate.id == repo_input.id
            )
        except StopIteration as exc:
            raise NotFoundException(
                message=f'Тариф доставки id: {repo_input.id} не найден.',
                code='DELIVERY_RATE_NOT_FOUND',
            ) from exc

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

    async def suggest_direction_costs(
        self,
        repo_input: SuggestDirectionCostsRepoInput,
    ) -> SuggestDirectionCostsRepoOutput:
        direction_costs: list[DirectionCostRepoOutputDTO] = []
        for delivery_rate in self.delivery_rate_details:
            if not self._matches_suggest_direction_costs_delivery_rate(delivery_rate, repo_input):
                continue
            for direction_cost in delivery_rate.direction_costs:
                if self._matches_suggest_direction_costs_direction_cost(direction_cost, repo_input):
                    direction_costs.append(direction_cost)

        return SuggestDirectionCostsRepoOutput(
            direction_costs=tuple(sorted(direction_costs, key=lambda item: item.id)),
        )

    @classmethod
    def _matches_suggest_direction_costs_delivery_rate(
        cls,
        delivery_rate: GetDeliveryRateRepoOutput,
        repo_input: SuggestDirectionCostsRepoInput,
    ) -> bool:
        if delivery_rate.period_start_at > repo_input.period.end_at:
            return False
        if delivery_rate.period_end_at is not None and delivery_rate.period_end_at < repo_input.period.start_at:
            return False

        if repo_input.loading_region_ids and not any(
            loading_place.id in repo_input.loading_region_ids and loading_place.type == LoadingPlaceTypesEnum.REGION
            for loading_place in delivery_rate.loading_places
        ):
            return False

        if repo_input.loading_railway_station_ids and not any(  # noqa SIM103
            loading_place.id in repo_input.loading_railway_station_ids
            and loading_place.type == LoadingPlaceTypesEnum.RAILWAY_STATION
            for loading_place in delivery_rate.loading_places
        ):
            return False

        return True

    @staticmethod
    def _matches_suggest_direction_costs_direction_cost(
        direction_cost: DirectionCostRepoOutputDTO,
        repo_input: SuggestDirectionCostsRepoInput,
    ) -> bool:
        if repo_input.vehicle_type_id is not None and not any(
            vehicle_type.id == repo_input.vehicle_type_id for vehicle_type in direction_cost.vehicle_types
        ):
            return False

        return not (
            repo_input.product_group_id is not None
            and not any(
                product_group.id == repo_input.product_group_id for product_group in direction_cost.product_groups
            )
        )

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
