from __future__ import annotations

from uuid import uuid4

from sqlalchemy import insert, select
from sqlalchemy.exc import IntegrityError

from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.domain.exceptions import NotFoundException, RepoException
from src.tariffication.adapters.db.models.delivery_rates import (
    DeliveryRate,
    DirectionCost,
    m2m_delivery_rate_railway_station,
    m2m_delivery_rate_region,
    m2m_product_group_direction_cost,
)
from src.tariffication.adapters.db.models.reference_books import ProductGroup, RailwayStation, Region, VehicleType
from src.tariffication.adapters.db.models.users import ResponsiblePerson
from src.tariffication.domain.delivery_rate.repo import DeliveryRatesAbstractRepo
from src.tariffication.domain.delivery_rate.repo_dto import (
    CreateDeliveryRateRepoInput,
    CreateDeliveryRateRepoOutput,
)
from src.tariffication.domain.enums import (
    RegionTypesEnum,
    StatusesEnum,
)


class DeliveryRatesAlchemyRepo(DeliveryRatesAbstractRepo, AlchemyBaseRepo):
    async def create(self, dto: CreateDeliveryRateRepoInput) -> CreateDeliveryRateRepoOutput:
        async with self.session_manager.use_session() as session:
            responsible_person_id = await session.scalar(
                select(ResponsiblePerson.id).where(
                    ResponsiblePerson.user_id == dto.user_id,
                    ResponsiblePerson.is_archived.is_(False),
                ),
            )
            if responsible_person_id is None:
                raise NotFoundException(
                    message='Ответственное лицо для пользователя не найдено.',
                    code='RESPONSIBLE_PERSON_NOT_FOUND',
                )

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
                loading_places_view=await self._get_loading_places_view(dto=dto),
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
                    vehicle_type_id=direction_cost.vehicle_type_id,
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
            m2m_product_groups: list[dict[str, int]] = []
            for i, direction_cost in enumerate(direction_costs):
                dto_direction_cost = dto.direction_costs[i]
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
            if m2m_product_groups:
                await session.execute(insert(m2m_product_group_direction_cost), m2m_product_groups)
                await session.flush()
            return CreateDeliveryRateRepoOutput(id=delivery_rate.id)

    async def _get_loading_places_view(self, dto: CreateDeliveryRateRepoInput) -> str:
        names: list[str] = []
        async with self.session_manager.use_session() as session:
            if dto.region_ids:
                regions = (
                    await session.execute(
                        select(Region.id, Region.name).where(
                            Region.id.in_(dto.region_ids),
                            Region.is_archived.is_(False),
                        ),
                    )
                ).all()
                region_names_by_id = {region.id: region.name for region in regions}
                names.extend(region_names_by_id[region_id] for region_id in dto.region_ids)
            if dto.railway_station_ids:
                railway_stations = (
                    await session.execute(
                        select(RailwayStation.id, RailwayStation.name).where(
                            RailwayStation.id.in_(dto.railway_station_ids),
                            RailwayStation.is_archived.is_(False),
                        ),
                    )
                ).all()
                railway_station_names_by_id = {
                    railway_station.id: railway_station.name for railway_station in railway_stations
                }
                names.extend(
                    railway_station_names_by_id[railway_station_id] for railway_station_id in dto.railway_station_ids
                )
        return ', '.join(names)

    async def railway_stations_exist(self, ids: list[int]) -> bool:
        railway_stations_exist, _ = await self.objects_exist(
            RailwayStation.is_archived.is_(False),
            model=RailwayStation,
            ids=ids,
        )
        return railway_stations_exist

    async def regions_exist(self, ids: list[int]) -> bool:
        regions_exist, _ = await self.objects_exist(
            Region.is_archived.is_(False),
            Region.type.in_([RegionTypesEnum.CITY, RegionTypesEnum.TOWN, RegionTypesEnum.DISTRICT]),
            model=Region,
            ids=ids,
        )
        return regions_exist

    async def vehicle_types_exist(self, ids: list[int]) -> bool:
        types_exist, _ = await self.objects_exist(
            VehicleType.is_archived.is_(False),
            model=VehicleType,
            ids=ids,
        )
        return types_exist

    async def product_groups_exist(self, ids: list[int]) -> bool:
        product_groups_exist, _ = await self.objects_exist(
            ProductGroup.is_archived.is_(False),
            model=ProductGroup,
            ids=ids,
        )
        return product_groups_exist


class DeliveryRatesInMemoryRepo(DeliveryRatesAbstractRepo):
    def __init__(self):
        super().__init__()
        self.created_objects: list[dict[int, CreateDeliveryRateRepoInput]] = []
        self.last_id = 0
        self.is_railway_stations_exist = True
        self.is_regions_exist = True
        self.is_vehicle_types_exist = True
        self.is_product_groups_exist = True

    async def create(self, dto: CreateDeliveryRateRepoInput) -> CreateDeliveryRateRepoOutput:
        self.last_id = self.last_id + 1
        self.created_objects.append({self.last_id: dto})
        return CreateDeliveryRateRepoOutput(id=self.last_id)

    async def railway_stations_exist(self, ids: list[int]) -> bool:
        return self.is_railway_stations_exist

    async def regions_exist(self, ids: list[int]) -> bool:
        return self.is_regions_exist

    async def vehicle_types_exist(self, ids: list[int]) -> bool:
        return self.is_vehicle_types_exist

    async def product_groups_exist(self, ids: list[int]) -> bool:
        return self.is_product_groups_exist
