from __future__ import annotations

import datetime as dt
from dataclasses import replace
from uuid import NAMESPACE_OID, UUID, uuid4, uuid5

from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.shared_kernel.domain.exceptions import NotFoundException, RepoException
from src.tariffication.adapters.db.models.delivery_rates import (
    DeliveryRate,
    DirectionCost,
    m2m_delivery_rate_railway_station,
    m2m_delivery_rate_region,
    m2m_product_group_direction_cost,
    m2m_vehicle_type_direction_cost,
)
from src.tariffication.adapters.db.models.reference_books import ProductGroup, RailwayStation, Region, VehicleType
from src.tariffication.adapters.db.models.users import ResponsiblePerson
from src.tariffication.domain.delivery_rate.repo import DeliveryRatesAbstractRepo
from src.tariffication.domain.delivery_rate.repo_dto import (
    ChangeDeliveryRateStatusRepoInput,
    ChangeDeliveryRateStatusRepoOutput,
    CreateDeliveryRateRepoInput,
    DeliveryRateRepoOutput,
    DirectionCostRepoDTO,
    DirectionCostRepoOutputDTO,
    ExpireDeliveryRateRepoOutput,
    UpdateDeliveryRateRepoInput,
)
from src.tariffication.domain.enums import (
    RegionTypesEnum,
    StatusesEnum,
)


class DeliveryRatesAlchemyRepo(DeliveryRatesAbstractRepo, AlchemyBaseRepo):
    async def create(self, dto: CreateDeliveryRateRepoInput) -> DeliveryRateRepoOutput:
        async with self.session_manager.use_session() as session:
            responsible_person = (
                await session.execute(
                    select(ResponsiblePerson.id, ResponsiblePerson.guid).where(
                        ResponsiblePerson.user_id == dto.user_id,
                        ResponsiblePerson.is_archived.is_(False),
                    ),
                )
            ).one_or_none()
            if responsible_person is None:
                raise NotFoundException(
                    message='Ответственное лицо для пользователя не найдено.',
                    code='RESPONSIBLE_PERSON_NOT_FOUND',
                )
            responsible_person_id = responsible_person.id
            responsible_person_guid = responsible_person.guid

            delivery_rate = DeliveryRate(
                status=StatusesEnum.DRAFT,
                responsible_person_id=responsible_person_id,
                period_start_at=dto.period_start_at,
                period_end_at=dto.period_end_at,
                transportation_type=dto.transportation_type,
                delivery_rule=dto.delivery_rule,
                time_control_type=dto.time_control_type,
                currency=dto.currency,
                is_time_in_hours=dto.is_time_in_hours,
                comment=dto.comment,
                is_sum_include_vat=dto.is_sum_with_vat,
                is_external=False,
                guid=uuid4(),
                loading_places_view=await self._get_loading_places_view(
                    region_ids=dto.region_ids,
                    railway_station_ids=dto.railway_station_ids,
                ),
            )
            session.add(delivery_rate)
            await session.flush()
            if dto.region_ids:
                await session.execute(
                    insert(m2m_delivery_rate_region),
                    [{'delivery_rate_id': delivery_rate.id, 'region_id': region_id} for region_id in dto.region_ids],
                )
            if dto.railway_station_ids:
                await session.execute(
                    insert(m2m_delivery_rate_railway_station),
                    [
                        {'delivery_rate_id': delivery_rate.id, 'railway_station_id': railway_station_id}
                        for railway_station_id in dto.railway_station_ids
                    ],
                )
            direction_costs = [
                DirectionCost(
                    delivery_rate_id=delivery_rate.id,
                    region_id=direction_cost.region_id,
                    railway_station_id=direction_cost.railway_station_id,
                    customer_delivery_cost=direction_cost.customer_delivery_cost,
                    expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                    vat=direction_cost.vat,
                    gross_weight=direction_cost.gross_weight,
                    search_time=direction_cost.search_time,
                    delivery_time=direction_cost.delivery_time,
                )
                for direction_cost in dto.direction_costs
            ]
            session.add_all(direction_costs)
            try:
                await session.flush()
            except IntegrityError as exc:
                raise RepoException(
                    message=(
                        'У каждой стоимости по направлению должно быть указано ровно одно из: регион или ЖД-станция.'
                    ),
                    code='DIRECTIONS_COST_EXCLUSIVE_PLACE',
                ) from exc
            m2m_vehicle_types: list[dict[str, int]] = []
            m2m_product_groups: list[dict[str, int]] = []
            for i, direction_cost in enumerate(direction_costs):
                dto_direction_cost = dto.direction_costs[i]
                if dto_direction_cost.vehicle_type_ids:
                    m2m_vehicle_types.extend(
                        [
                            {
                                'vehicle_type_id': vehicle_type_id,
                                'direction_cost_id': direction_cost.id,
                            }
                            for vehicle_type_id in dto_direction_cost.vehicle_type_ids
                        ]
                    )
                if dto_direction_cost.product_group_ids:
                    m2m_product_groups.extend(
                        [
                            {
                                'product_group_id': product_group_id,
                                'direction_cost_id': direction_cost.id,
                            }
                            for product_group_id in dto_direction_cost.product_group_ids
                        ]
                    )
            if m2m_vehicle_types:
                await session.execute(insert(m2m_vehicle_type_direction_cost), m2m_vehicle_types)
                await session.flush()
            if m2m_product_groups:
                await session.execute(insert(m2m_product_group_direction_cost), m2m_product_groups)
                await session.flush()
            return await self._build_delivery_rate_repo_output(
                session=session,
                delivery_rate=delivery_rate,
                region_ids=dto.region_ids,
                railway_station_ids=dto.railway_station_ids,
                direction_costs=direction_costs,
                dto_direction_costs=dto.direction_costs,
                responsible_person_guid=responsible_person_guid,
            )

    async def update(self, dto: UpdateDeliveryRateRepoInput) -> DeliveryRateRepoOutput:
        async with self.session_manager.use_session() as session:
            delivery_rate = await session.get(DeliveryRate, dto.id)
            delivery_rate.period_start_at = dto.period_start_at
            delivery_rate.period_end_at = dto.period_end_at
            delivery_rate.transportation_type = dto.transportation_type
            delivery_rate.delivery_rule = dto.delivery_rule
            delivery_rate.time_control_type = dto.time_control_type
            delivery_rate.currency = dto.currency
            delivery_rate.is_time_in_hours = dto.is_time_in_hours
            delivery_rate.comment = dto.comment
            delivery_rate.is_sum_include_vat = dto.is_sum_with_vat
            delivery_rate.loading_places_view = await self._get_loading_places_view(
                region_ids=dto.region_ids,
                railway_station_ids=dto.railway_station_ids,
            )

            await session.execute(
                delete(m2m_delivery_rate_region).where(m2m_delivery_rate_region.c.delivery_rate_id == dto.id),
            )
            await session.execute(
                delete(m2m_delivery_rate_railway_station).where(
                    m2m_delivery_rate_railway_station.c.delivery_rate_id == dto.id,
                ),
            )
            if dto.region_ids:
                await session.execute(
                    insert(m2m_delivery_rate_region),
                    [{'delivery_rate_id': dto.id, 'region_id': region_id} for region_id in dto.region_ids],
                )
            if dto.railway_station_ids:
                await session.execute(
                    insert(m2m_delivery_rate_railway_station),
                    [
                        {'delivery_rate_id': dto.id, 'railway_station_id': railway_station_id}
                        for railway_station_id in dto.railway_station_ids
                    ],
                )

            await session.execute(delete(DirectionCost).where(DirectionCost.delivery_rate_id == dto.id))
            direction_costs = [
                DirectionCost(
                    delivery_rate_id=dto.id,
                    region_id=direction_cost.region_id,
                    railway_station_id=direction_cost.railway_station_id,
                    customer_delivery_cost=direction_cost.customer_delivery_cost,
                    expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                    vat=direction_cost.vat,
                    gross_weight=direction_cost.gross_weight,
                    search_time=direction_cost.search_time,
                    delivery_time=direction_cost.delivery_time,
                )
                for direction_cost in dto.direction_costs
            ]
            session.add_all(direction_costs)
            try:
                await session.flush()
            except IntegrityError as exc:
                raise RepoException(
                    message=(
                        'У каждой стоимости по направлению должно быть указано ровно одно из: регион или ЖД-станция.'
                    ),
                    code='DIRECTIONS_COST_EXCLUSIVE_PLACE',
                ) from exc
            m2m_vehicle_types: list[dict[str, int]] = []
            m2m_product_groups: list[dict[str, int]] = []
            for index, direction_cost in enumerate(direction_costs):
                dto_direction_cost = dto.direction_costs[index]
                if dto_direction_cost.vehicle_type_ids:
                    m2m_vehicle_types.extend(
                        [
                            {
                                'vehicle_type_id': vehicle_type_id,
                                'direction_cost_id': direction_cost.id,
                            }
                            for vehicle_type_id in dto_direction_cost.vehicle_type_ids
                        ]
                    )
                if dto_direction_cost.product_group_ids:
                    m2m_product_groups.extend(
                        [
                            {
                                'product_group_id': product_group_id,
                                'direction_cost_id': direction_cost.id,
                            }
                            for product_group_id in dto_direction_cost.product_group_ids
                        ]
                    )
            if m2m_vehicle_types:
                await session.execute(insert(m2m_vehicle_type_direction_cost), m2m_vehicle_types)
                await session.flush()
            if m2m_product_groups:
                await session.execute(insert(m2m_product_group_direction_cost), m2m_product_groups)
                await session.flush()
            return await self._build_delivery_rate_repo_output(
                session=session,
                delivery_rate=delivery_rate,
                region_ids=dto.region_ids,
                railway_station_ids=dto.railway_station_ids,
                direction_costs=direction_costs,
                dto_direction_costs=dto.direction_costs,
            )

    async def _fetch_guid_map(
        self,
        session: AsyncSession,
        model: type[Base],
        ids: set[int],
    ) -> dict[int, UUID]:
        if not ids:
            return {}
        rows = (await session.execute(select(model.id, model.guid).where(model.id.in_(ids)))).all()
        return {row.id: row.guid for row in rows}

    async def _build_delivery_rate_repo_output(
        self,
        *,
        session: AsyncSession,
        delivery_rate: DeliveryRate,
        region_ids: tuple[int, ...],
        railway_station_ids: tuple[int, ...],
        direction_costs: list[DirectionCost],
        dto_direction_costs: tuple[DirectionCostRepoDTO, ...],
        responsible_person_guid: UUID | None = None,
    ) -> DeliveryRateRepoOutput:
        region_ids_to_fetch = set(region_ids)
        railway_station_ids_to_fetch = set(railway_station_ids)
        vehicle_type_ids_to_fetch: set[int] = set()
        product_group_ids_to_fetch: set[int] = set()

        for direction_cost in direction_costs:
            if direction_cost.region_id is not None:
                region_ids_to_fetch.add(direction_cost.region_id)
            if direction_cost.railway_station_id is not None:
                railway_station_ids_to_fetch.add(direction_cost.railway_station_id)

        for dto_direction_cost in dto_direction_costs:
            product_group_ids_to_fetch.update(dto_direction_cost.product_group_ids)
            vehicle_type_ids_to_fetch.update(dto_direction_cost.vehicle_type_ids)

        region_guid_by_id = await self._fetch_guid_map(session, Region, region_ids_to_fetch)
        railway_station_guid_by_id = await self._fetch_guid_map(session, RailwayStation, railway_station_ids_to_fetch)
        vehicle_type_guid_by_id = await self._fetch_guid_map(session, VehicleType, vehicle_type_ids_to_fetch)
        product_group_guid_by_id = await self._fetch_guid_map(session, ProductGroup, product_group_ids_to_fetch)
        if responsible_person_guid is None:
            responsible_person_guid = await session.scalar(
                select(ResponsiblePerson.guid).where(ResponsiblePerson.id == delivery_rate.responsible_person_id),
            )

        direction_cost_outputs = tuple(
            DirectionCostRepoOutputDTO(
                id=direction_cost.id,
                region_guid=region_guid_by_id.get(direction_cost.region_id) if direction_cost.region_id else None,
                railway_station_guid=(
                    railway_station_guid_by_id.get(direction_cost.railway_station_id)
                    if direction_cost.railway_station_id
                    else None
                ),
                vehicle_type_guids=tuple(
                    vehicle_type_guid_by_id[vehicle_type_id]
                    for vehicle_type_id in dto_direction_cost.vehicle_type_ids
                ),
                product_group_guids=tuple(
                    product_group_guid_by_id[product_group_id]
                    for product_group_id in dto_direction_cost.product_group_ids
                ),
                customer_delivery_cost=direction_cost.customer_delivery_cost,
                expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                vat=direction_cost.vat,
                gross_weight=direction_cost.gross_weight,
                search_time=direction_cost.search_time,
                delivery_time=direction_cost.delivery_time,
            )
            for direction_cost, dto_direction_cost in zip(direction_costs, dto_direction_costs, strict=True)
        )

        return DeliveryRateRepoOutput(
            id=delivery_rate.id,
            guid=delivery_rate.guid,
            status=delivery_rate.status,
            transportation_type=delivery_rate.transportation_type,
            period_start_at=delivery_rate.period_start_at,
            period_end_at=delivery_rate.period_end_at,
            delivery_rule=delivery_rate.delivery_rule,
            time_control_type=delivery_rate.time_control_type,
            currency=delivery_rate.currency,
            is_sum_with_vat=delivery_rate.is_sum_include_vat,
            is_time_in_hours=delivery_rate.is_time_in_hours,
            comment=delivery_rate.comment,
            responsible_person_guid=responsible_person_guid,
            region_guids=tuple(region_guid_by_id[region_id] for region_id in region_ids),
            railway_station_guids=tuple(
                railway_station_guid_by_id[railway_station_id] for railway_station_id in railway_station_ids
            ),
            direction_costs=direction_cost_outputs,
        )

    async def _get_loading_places_view(
        self,
        *,
        region_ids: list[int],
        railway_station_ids: list[int],
    ) -> str:
        names: list[str] = []
        async with self.session_manager.use_session() as session:
            if region_ids:
                regions = (
                    await session.execute(
                        select(Region.id, Region.name).where(
                            Region.id.in_(region_ids),
                            Region.is_archived.is_(False),
                        ),
                    )
                ).all()
                region_names_by_id = {region.id: region.name for region in regions}
                names.extend(region_names_by_id[region_id] for region_id in region_ids)
            if railway_station_ids:
                railway_stations = (
                    await session.execute(
                        select(RailwayStation.id, RailwayStation.name).where(
                            RailwayStation.id.in_(railway_station_ids),
                            RailwayStation.is_archived.is_(False),
                        ),
                    )
                ).all()
                railway_station_names_by_id = {
                    railway_station.id: railway_station.name for railway_station in railway_stations
                }
                names.extend(
                    railway_station_names_by_id[railway_station_id] for railway_station_id in railway_station_ids
                )
        return ', '.join(names)

    async def change_status(self, dto: ChangeDeliveryRateStatusRepoInput) -> ChangeDeliveryRateStatusRepoOutput:
        stmt = (
            select(DeliveryRate)
            .where(DeliveryRate.id == dto.id)
            .options(load_only(DeliveryRate.guid, DeliveryRate.status))
        )
        async with self.session_manager.use_transaction() as session:
            await session.execute(update(DeliveryRate), [{'id': dto.id, 'status': dto.status}])
            result = (await session.execute(stmt)).scalar()
            return ChangeDeliveryRateStatusRepoOutput(
                id=dto.id,
                status=result.status,
                guid=result.guid,
            )

    async def exists(self, id_: int) -> bool:
        return await self.object_exists(DeliveryRate.id == id_)

    async def railway_stations_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        return await self.objects_exist(
            RailwayStation.is_archived.is_(False),
            model=RailwayStation,
            ids=ids,
        )

    async def regions_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        return await self.objects_exist(
            Region.is_archived.is_(False),
            Region.type.in_([RegionTypesEnum.CITY, RegionTypesEnum.TOWN, RegionTypesEnum.DISTRICT]),
            model=Region,
            ids=ids,
        )

    async def vehicle_types_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        return await self.objects_exist(
            VehicleType.is_archived.is_(False),
            model=VehicleType,
            ids=ids,
        )

    async def product_groups_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        return await self.objects_exist(
            ProductGroup.is_archived.is_(False),
            model=ProductGroup,
            ids=ids,
        )

    async def expire_delivery_rates(self) -> list[ExpireDeliveryRateRepoOutput]:
        stmt = (
            select(DeliveryRate)
            .where(
                DeliveryRate.status == StatusesEnum.ACTIVE,
                DeliveryRate.period_end_at.isnot(None),
                DeliveryRate.period_end_at < dt.datetime.now(tz=dt.UTC),
            )
            .options(
                load_only(DeliveryRate.guid, DeliveryRate.id),
            )
        )
        async with self.session_manager.use_transaction() as session:
            delivery_rates = (await session.execute(stmt)).scalars().all()
            if delivery_rates:
                await session.execute(
                    update(DeliveryRate),
                    [{'id': delivery_rate.id, 'status': StatusesEnum.EXPIRED} for delivery_rate in delivery_rates],
                )
        return [
            ExpireDeliveryRateRepoOutput(
                id=delivery_rate.id,
                guid=delivery_rate.guid,
            )
            for delivery_rate in delivery_rates
        ]


class DeliveryRatesInMemoryRepo(DeliveryRatesAbstractRepo):
    def __init__(self):
        super().__init__()
        self.created_objects: list[dict[int, CreateDeliveryRateRepoInput]] = []
        self.updated_objects: list[dict[int, UpdateDeliveryRateRepoInput]] = []
        self.changed_status_objects: list[dict[int, ChangeDeliveryRateStatusRepoInput]] = []
        self.expired_ids: list[int] = []
        self.expire_calls = 0
        self.write_output: DeliveryRateRepoOutput | None = None
        self.last_output: DeliveryRateRepoOutput | None = None
        self._stored_outputs: dict[int, DeliveryRateRepoOutput] = {}
        self._direction_cost_id_counter = 0
        self.last_id = 0
        self.is_railway_stations_exist = True
        self.is_regions_exist = True
        self.is_vehicle_types_exist = True
        self.is_product_groups_exist = True
        self.is_exists = True

    async def create(self, dto: CreateDeliveryRateRepoInput) -> DeliveryRateRepoOutput:
        self.last_id = self.last_id + 1
        self.created_objects.append({self.last_id: dto})
        output = self._build_delivery_rate_repo_output(
            delivery_rate_id=self.last_id,
            dto=dto,
            responsible_person_guid=self._entity_guid('responsible_person', dto.user_id),
        )
        self._stored_outputs[self.last_id] = output
        self.last_output = output
        if self.write_output is not None:
            return self.write_output
        return output

    async def update(self, dto: UpdateDeliveryRateRepoInput) -> DeliveryRateRepoOutput:
        if not any(dto.id in created_object for created_object in self.created_objects):
            raise NotFoundException(
                message='Тариф доставки не найден.',
                code='DELIVERY_RATE_NOT_FOUND',
            )
        self.updated_objects.append({dto.id: dto})
        existing_output = self._stored_outputs.get(dto.id)
        output = self._build_delivery_rate_repo_output(
            delivery_rate_id=dto.id,
            dto=dto,
            guid=(existing_output.guid if existing_output is not None else self._entity_guid('delivery_rate', dto.id)),
            status=existing_output.status if existing_output is not None else StatusesEnum.DRAFT,
            responsible_person_guid=(
                existing_output.responsible_person_guid
                if existing_output is not None
                else self._entity_guid('responsible_person', 1)
            ),
        )
        self._stored_outputs[dto.id] = output
        self.last_output = output
        if self.write_output is not None:
            return self.write_output
        return output

    @staticmethod
    def _entity_guid(entity_type: str, entity_id: int) -> UUID:
        return uuid5(NAMESPACE_OID, f'delivery_rate_in_memory_repo.{entity_type}.{entity_id}')

    def _next_direction_cost_id(self) -> int:
        self._direction_cost_id_counter += 1
        return self._direction_cost_id_counter

    def _build_direction_cost_outputs(
        self,
        direction_costs: tuple[DirectionCostRepoDTO, ...],
    ) -> tuple[DirectionCostRepoOutputDTO, ...]:
        return tuple(
            DirectionCostRepoOutputDTO(
                id=self._next_direction_cost_id(),
                region_guid=(
                    self._entity_guid('region', direction_cost.region_id)
                    if direction_cost.region_id is not None
                    else None
                ),
                railway_station_guid=(
                    self._entity_guid('railway_station', direction_cost.railway_station_id)
                    if direction_cost.railway_station_id is not None
                    else None
                ),
                vehicle_type_guids=tuple(
                    self._entity_guid('vehicle_type', vehicle_type_id)
                    for vehicle_type_id in direction_cost.vehicle_type_ids
                ),
                product_group_guids=tuple(
                    self._entity_guid('product_group', product_group_id)
                    for product_group_id in direction_cost.product_group_ids
                ),
                customer_delivery_cost=direction_cost.customer_delivery_cost,
                expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                vat=direction_cost.vat,
                gross_weight=direction_cost.gross_weight,
                search_time=direction_cost.search_time,
                delivery_time=direction_cost.delivery_time,
            )
            for direction_cost in direction_costs
        )

    def _build_delivery_rate_repo_output(
        self,
        *,
        delivery_rate_id: int,
        dto: CreateDeliveryRateRepoInput | UpdateDeliveryRateRepoInput,
        guid: UUID | None = None,
        status: StatusesEnum = StatusesEnum.DRAFT,
        responsible_person_guid: UUID | None = None,
    ) -> DeliveryRateRepoOutput:
        return DeliveryRateRepoOutput(
            id=delivery_rate_id,
            guid=guid if guid is not None else self._entity_guid('delivery_rate', delivery_rate_id),
            status=status,
            transportation_type=dto.transportation_type,
            period_start_at=dto.period_start_at,
            period_end_at=dto.period_end_at,
            delivery_rule=dto.delivery_rule,
            time_control_type=dto.time_control_type,
            currency=dto.currency,
            is_sum_with_vat=dto.is_sum_with_vat,
            is_time_in_hours=dto.is_time_in_hours,
            comment=dto.comment,
            responsible_person_guid=(
                responsible_person_guid
                if responsible_person_guid is not None
                else self._entity_guid('responsible_person', 1)
            ),
            region_guids=tuple(self._entity_guid('region', region_id) for region_id in dto.region_ids),
            railway_station_guids=tuple(
                self._entity_guid('railway_station', railway_station_id)
                for railway_station_id in dto.railway_station_ids
            ),
            direction_costs=self._build_direction_cost_outputs(dto.direction_costs),
        )

    async def exists(self, id_: int) -> bool:
        return self.is_exists

    async def railway_stations_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        return ObjectsExistRepoOutput(
            is_exist=self.is_railway_stations_exist,
            missing_ids=tuple(ids) if not self.is_railway_stations_exist else None,
        )

    async def regions_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        return ObjectsExistRepoOutput(
            is_exist=self.is_regions_exist,
            missing_ids=tuple(ids) if not self.is_regions_exist else None,
        )

    async def vehicle_types_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        return ObjectsExistRepoOutput(
            is_exist=self.is_vehicle_types_exist,
            missing_ids=tuple(ids) if not self.is_vehicle_types_exist else None,
        )

    async def product_groups_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        return ObjectsExistRepoOutput(
            is_exist=self.is_product_groups_exist,
            missing_ids=tuple(ids) if not self.is_product_groups_exist else None,
        )

    async def change_status(self, dto: ChangeDeliveryRateStatusRepoInput) -> ChangeDeliveryRateStatusRepoOutput:
        self.changed_status_objects.append({dto.id: dto})
        existing_output = self._stored_outputs.get(dto.id)
        guid = existing_output.guid if existing_output is not None else self._entity_guid('delivery_rate', dto.id)
        if existing_output is not None:
            self._stored_outputs[dto.id] = replace(existing_output, status=dto.status)
        return ChangeDeliveryRateStatusRepoOutput(
            id=dto.id,
            status=dto.status,
            guid=guid,
        )

    async def expire_delivery_rates(self) -> list[ExpireDeliveryRateRepoOutput]:
        self.expire_calls += 1
        return [
            ExpireDeliveryRateRepoOutput(
                id=delivery_rate_id,
                guid=self._entity_guid('delivery_rate', delivery_rate_id),
            )
            for delivery_rate_id in self.expired_ids
        ]
