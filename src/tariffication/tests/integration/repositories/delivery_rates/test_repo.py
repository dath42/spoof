from __future__ import annotations

import datetime as dt
from collections.abc import Awaitable, Callable

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.api.web.tariffication.common_enums import StatusEnum
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.shared_kernel.domain.exceptions import NotFoundException, RepoException
from src.tariffication.adapters.db.models.delivery_rates import DeliveryRate, DirectionCost
from src.tariffication.adapters.db.models.users import ResponsiblePerson
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesAlchemyRepo
from src.tariffication.domain.delivery_rate.repo_dto import (
    ChangeDeliveryRateStatusRepoInput,
    ChangeDeliveryRateStatusRepoOutput,
    CreateDeliveryRateRepoInput,
    DirectionCostRepoDTO,
    ExpireDeliveryRateRepoOutput,
    UpdateDeliveryRateRepoInput,
)
from src.tariffication.domain.enums import StatusesEnum


class TestDeliveryRatesAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self, delivery_rates_repo: DeliveryRatesAlchemyRepo):
        self.repo = delivery_rates_repo

    @staticmethod
    async def fetch_delivery_rate(
        db_session: AsyncSession,
        delivery_rate_id: int,
    ) -> DeliveryRate | None:
        result = await db_session.execute(
            select(DeliveryRate)
            .where(DeliveryRate.id == delivery_rate_id)
            .options(
                selectinload(DeliveryRate.regions),
                selectinload(DeliveryRate.railway_stations),
                selectinload(DeliveryRate.directions_cost).selectinload(DirectionCost.product_groups),
                selectinload(DeliveryRate.directions_cost).selectinload(DirectionCost.vehicle_types),
            ),
        )
        return result.scalar_one_or_none()

    @pytest.mark.asyncio
    async def test_railway_stations_exist__both_ids_exist__returns_true(
        self,
        delivery_rates_two_railway_station_ids: list[int],
    ) -> None:
        # arrange
        ids = delivery_rates_two_railway_station_ids

        # act
        result = await self.repo.railway_stations_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=True, missing_ids=None)

    @pytest.mark.asyncio
    async def test_railway_stations_exist__one_exists_one_missing__returns_false(
        self,
        delivery_rates_two_railway_station_ids: list[int],
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        ids = [delivery_rates_two_railway_station_ids[0], delivery_rates_nonexistent_id]

        # act
        result = await self.repo.railway_stations_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(
            is_exist=False,
            missing_ids=(delivery_rates_nonexistent_id,),
        )

    @pytest.mark.asyncio
    async def test_railway_stations_exist__both_ids_missing__returns_false(
        self,
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        ids = [delivery_rates_nonexistent_id, delivery_rates_nonexistent_id + 1]

        # act
        result = await self.repo.railway_stations_exist(ids=ids)

        # assert
        assert result.is_exist is False
        assert set(result.missing_ids) == {delivery_rates_nonexistent_id, delivery_rates_nonexistent_id + 1}

    @pytest.mark.asyncio
    async def test_railway_stations_exist__one_active_one_archived__returns_false(
        self,
        delivery_rates_active_and_archived_railway_station_ids: list[int],
    ) -> None:
        # arrange
        ids = delivery_rates_active_and_archived_railway_station_ids

        # act
        result = await self.repo.railway_stations_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(
            is_exist=False,
            missing_ids=(ids[1],),
        )

    @pytest.mark.asyncio
    async def test_regions_exist__both_ids_exist__returns_true(
        self,
        delivery_rates_two_region_ids: list[int],
    ) -> None:
        # arrange
        ids = delivery_rates_two_region_ids

        # act
        result = await self.repo.regions_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=True, missing_ids=None)

    @pytest.mark.asyncio
    async def test_regions_exist__one_exists_one_missing__returns_false(
        self,
        delivery_rates_two_region_ids: list[int],
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        ids = [delivery_rates_two_region_ids[0], delivery_rates_nonexistent_id]

        # act
        result = await self.repo.regions_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(
            is_exist=False,
            missing_ids=(delivery_rates_nonexistent_id,),
        )

    @pytest.mark.asyncio
    async def test_regions_exist__both_ids_missing__returns_false(
        self,
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        ids = [delivery_rates_nonexistent_id, delivery_rates_nonexistent_id + 1]

        # act
        result = await self.repo.regions_exist(ids=ids)

        # assert
        assert result.is_exist is False
        assert set(result.missing_ids) == {delivery_rates_nonexistent_id, delivery_rates_nonexistent_id + 1}

    @pytest.mark.asyncio
    async def test_regions_exist__one_active_one_archived__returns_false(
        self,
        delivery_rates_active_and_archived_region_ids: list[int],
    ) -> None:
        # arrange
        ids = delivery_rates_active_and_archived_region_ids

        # act
        result = await self.repo.regions_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(
            is_exist=False,
            missing_ids=(ids[1],),
        )

    @pytest.mark.asyncio
    async def test_vehicle_types_exist__both_ids_exist__returns_true(
        self,
        delivery_rates_two_vehicle_type_ids: list[int],
    ) -> None:
        # arrange
        ids = delivery_rates_two_vehicle_type_ids

        # act
        result = await self.repo.vehicle_types_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=True, missing_ids=None)

    @pytest.mark.asyncio
    async def test_vehicle_types_exist__one_exists_one_missing__returns_false(
        self,
        delivery_rates_two_vehicle_type_ids: list[int],
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        ids = [delivery_rates_two_vehicle_type_ids[0], delivery_rates_nonexistent_id]

        # act
        result = await self.repo.vehicle_types_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(
            is_exist=False,
            missing_ids=(delivery_rates_nonexistent_id,),
        )

    @pytest.mark.asyncio
    async def test_vehicle_types_exist__both_ids_missing__returns_false(
        self,
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        ids = [delivery_rates_nonexistent_id, delivery_rates_nonexistent_id + 1]

        # act
        result = await self.repo.vehicle_types_exist(ids=ids)

        # assert
        assert result.is_exist is False
        assert set(result.missing_ids) == {delivery_rates_nonexistent_id, delivery_rates_nonexistent_id + 1}

    @pytest.mark.asyncio
    async def test_vehicle_types_exist__one_active_one_archived__returns_false(
        self,
        delivery_rates_active_and_archived_vehicle_type_ids: list[int],
    ) -> None:
        # arrange
        ids = delivery_rates_active_and_archived_vehicle_type_ids

        # act
        result = await self.repo.vehicle_types_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(
            is_exist=False,
            missing_ids=(ids[1],),
        )

    @pytest.mark.asyncio
    async def test_product_groups_exist__both_ids_exist__returns_true(
        self,
        delivery_rates_two_product_group_ids: list[int],
    ) -> None:
        # arrange
        ids = delivery_rates_two_product_group_ids

        # act
        result = await self.repo.product_groups_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=True, missing_ids=None)

    @pytest.mark.asyncio
    async def test_product_groups_exist__one_exists_one_missing__returns_false(
        self,
        delivery_rates_two_product_group_ids: list[int],
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        ids = [delivery_rates_two_product_group_ids[0], delivery_rates_nonexistent_id]

        # act
        result = await self.repo.product_groups_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(
            is_exist=False,
            missing_ids=(delivery_rates_nonexistent_id,),
        )

    @pytest.mark.asyncio
    async def test_product_groups_exist__both_ids_missing__returns_false(
        self,
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        ids = [delivery_rates_nonexistent_id, delivery_rates_nonexistent_id + 1]

        # act
        result = await self.repo.product_groups_exist(ids=ids)

        # assert
        assert result.is_exist is False
        assert set(result.missing_ids) == {delivery_rates_nonexistent_id, delivery_rates_nonexistent_id + 1}

    @pytest.mark.asyncio
    async def test_product_groups_exist__one_active_one_archived__returns_false(
        self,
        delivery_rates_active_and_archived_product_group_ids: list[int],
    ) -> None:
        # arrange
        ids = delivery_rates_active_and_archived_product_group_ids

        # act
        result = await self.repo.product_groups_exist(ids=ids)

        # assert
        assert result == ObjectsExistRepoOutput(
            is_exist=False,
            missing_ids=(ids[1],),
        )

    @pytest.mark.asyncio
    async def test_create__responsible_person_not_found_for_user__raises_not_found_exception(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_user_id_without_responsible_person: int,
    ) -> None:
        # arrange
        dto = delivery_rates_create_repo_input_factory(
            delivery_rates_create_seed,
            user_id=delivery_rates_user_id_without_responsible_person,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.repo.create(dto=dto)

        # assert
        assert str(exc_info.value) == 'Ответственное лицо для пользователя не найдено.'
        assert exc_info.value.code == 'RESPONSIBLE_PERSON_NOT_FOUND'

    @pytest.mark.asyncio
    async def test_create__full_valid_dto__creates_delivery_rate_with_all_relations(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed)

        # act
        result = await self.repo.create(dto=dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, result.id)
        assert row is not None
        assert row.status == StatusesEnum.DRAFT
        assert row.period_start_at == dto.period_start_at
        assert row.period_end_at == dto.period_end_at
        assert row.transportation_type == dto.transportation_type
        assert row.delivery_rule == dto.delivery_rule
        assert row.time_control_type == dto.time_control_type
        assert row.currency == dto.currency
        assert row.is_time_in_hours == dto.is_time_in_hours
        assert row.comment == dto.comment
        assert row.is_sum_include_vat == dto.is_sum_with_vat
        assert row.is_external is False
        responsible_person_id = await db_session_in_active_transaction.scalar(
            select(ResponsiblePerson.id).where(
                ResponsiblePerson.user_id == dto.user_id,
                ResponsiblePerson.is_archived.is_(False),
            ),
        )
        assert responsible_person_id is not None
        assert row.responsible_person_id == responsible_person_id
        assert row.loading_places_view == (
            'pytest.delivery_rates.region-1, pytest.delivery_rates.region-2, '
            'pytest.delivery_rates.railway_station-1, pytest.delivery_rates.railway_station-2'
        )
        assert {region.id for region in row.regions} == set(dto.region_ids)
        assert {railway_station.id for railway_station in row.railway_stations} == set(dto.railway_station_ids)
        assert len(row.directions_cost) == len(dto.direction_costs)
        directions_cost_by_key = {
            (
                direction_cost.region_id,
                direction_cost.railway_station_id,
                tuple(sorted(vehicle_type.id for vehicle_type in direction_cost.vehicle_types)),
            ): direction_cost
            for direction_cost in row.directions_cost
        }
        for dto_direction_cost in dto.direction_costs:
            direction_cost = directions_cost_by_key[
                (
                    dto_direction_cost.region_id,
                    dto_direction_cost.railway_station_id,
                    tuple(sorted(dto_direction_cost.vehicle_type_ids)),
                )
            ]
            assert direction_cost.delivery_rate_id == row.id
            assert direction_cost.customer_delivery_cost == dto_direction_cost.customer_delivery_cost
            assert direction_cost.expeditor_delivery_cost == dto_direction_cost.expeditor_delivery_cost
            assert direction_cost.vat == dto_direction_cost.vat
            assert direction_cost.gross_weight == dto_direction_cost.gross_weight
            assert direction_cost.search_time == dto_direction_cost.search_time
            assert direction_cost.delivery_time == dto_direction_cost.delivery_time
            assert {product_group.id for product_group in direction_cost.product_groups} == set(
                dto_direction_cost.product_group_ids,
            )

    @pytest.mark.asyncio
    async def test_create__empty_region_ids__creates_delivery_rate_without_region_links(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed, region_ids=[])

        # act
        result = await self.repo.create(dto=dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, result.id)
        assert row is not None
        assert row.status == StatusesEnum.DRAFT
        assert row.period_start_at == dto.period_start_at
        assert row.period_end_at == dto.period_end_at
        assert row.transportation_type == dto.transportation_type
        assert row.delivery_rule == dto.delivery_rule
        assert row.time_control_type == dto.time_control_type
        assert row.currency == dto.currency
        assert row.is_time_in_hours == dto.is_time_in_hours
        assert row.comment == dto.comment
        assert row.is_sum_include_vat == dto.is_sum_with_vat
        assert row.is_external is False
        responsible_person_id = await db_session_in_active_transaction.scalar(
            select(ResponsiblePerson.id).where(
                ResponsiblePerson.user_id == dto.user_id,
                ResponsiblePerson.is_archived.is_(False),
            ),
        )
        assert responsible_person_id is not None
        assert row.responsible_person_id == responsible_person_id
        assert row.loading_places_view == (
            'pytest.delivery_rates.railway_station-1, pytest.delivery_rates.railway_station-2'
        )
        assert row.regions == []
        assert {railway_station.id for railway_station in row.railway_stations} == set(dto.railway_station_ids)
        assert len(row.directions_cost) == len(dto.direction_costs)
        directions_cost_by_key = {
            (
                direction_cost.region_id,
                direction_cost.railway_station_id,
                tuple(sorted(vehicle_type.id for vehicle_type in direction_cost.vehicle_types)),
            ): direction_cost
            for direction_cost in row.directions_cost
        }
        for dto_direction_cost in dto.direction_costs:
            direction_cost = directions_cost_by_key[
                (
                    dto_direction_cost.region_id,
                    dto_direction_cost.railway_station_id,
                    tuple(sorted(dto_direction_cost.vehicle_type_ids)),
                )
            ]
            assert direction_cost.delivery_rate_id == row.id
            assert direction_cost.customer_delivery_cost == dto_direction_cost.customer_delivery_cost
            assert direction_cost.expeditor_delivery_cost == dto_direction_cost.expeditor_delivery_cost
            assert direction_cost.vat == dto_direction_cost.vat
            assert direction_cost.gross_weight == dto_direction_cost.gross_weight
            assert direction_cost.search_time == dto_direction_cost.search_time
            assert direction_cost.delivery_time == dto_direction_cost.delivery_time
            assert {product_group.id for product_group in direction_cost.product_groups} == set(
                dto_direction_cost.product_group_ids,
            )

    @pytest.mark.asyncio
    async def test_create__empty_railway_station_ids__creates_delivery_rate_without_railway_station_links(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed, railway_station_ids=[])

        # act
        result = await self.repo.create(dto=dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, result.id)
        assert row is not None
        assert row.status == StatusesEnum.DRAFT
        assert row.period_start_at == dto.period_start_at
        assert row.period_end_at == dto.period_end_at
        assert row.transportation_type == dto.transportation_type
        assert row.delivery_rule == dto.delivery_rule
        assert row.time_control_type == dto.time_control_type
        assert row.currency == dto.currency
        assert row.is_time_in_hours == dto.is_time_in_hours
        assert row.comment == dto.comment
        assert row.is_sum_include_vat == dto.is_sum_with_vat
        assert row.is_external is False
        responsible_person_id = await db_session_in_active_transaction.scalar(
            select(ResponsiblePerson.id).where(
                ResponsiblePerson.user_id == dto.user_id,
                ResponsiblePerson.is_archived.is_(False),
            ),
        )
        assert responsible_person_id is not None
        assert row.responsible_person_id == responsible_person_id
        assert row.loading_places_view == 'pytest.delivery_rates.region-1, pytest.delivery_rates.region-2'
        assert {region.id for region in row.regions} == set(dto.region_ids)
        assert row.railway_stations == []
        assert len(row.directions_cost) == len(dto.direction_costs)
        directions_cost_by_key = {
            (
                direction_cost.region_id,
                direction_cost.railway_station_id,
                tuple(sorted(vehicle_type.id for vehicle_type in direction_cost.vehicle_types)),
            ): direction_cost
            for direction_cost in row.directions_cost
        }
        for dto_direction_cost in dto.direction_costs:
            direction_cost = directions_cost_by_key[
                (
                    dto_direction_cost.region_id,
                    dto_direction_cost.railway_station_id,
                    tuple(sorted(dto_direction_cost.vehicle_type_ids)),
                )
            ]
            assert direction_cost.delivery_rate_id == row.id
            assert direction_cost.customer_delivery_cost == dto_direction_cost.customer_delivery_cost
            assert direction_cost.expeditor_delivery_cost == dto_direction_cost.expeditor_delivery_cost
            assert direction_cost.vat == dto_direction_cost.vat
            assert direction_cost.gross_weight == dto_direction_cost.gross_weight
            assert direction_cost.search_time == dto_direction_cost.search_time
            assert direction_cost.delivery_time == dto_direction_cost.delivery_time
            assert {product_group.id for product_group in direction_cost.product_groups} == set(
                dto_direction_cost.product_group_ids,
            )

    @pytest.mark.asyncio
    async def test_create__without_direction_costs__creates_delivery_rate_without_direction_cost_rows(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed, direction_costs=[])

        # act
        result = await self.repo.create(dto=dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, result.id)
        assert row is not None
        assert row.status == StatusesEnum.DRAFT
        assert row.period_start_at == dto.period_start_at
        assert row.period_end_at == dto.period_end_at
        assert row.transportation_type == dto.transportation_type
        assert row.delivery_rule == dto.delivery_rule
        assert row.time_control_type == dto.time_control_type
        assert row.currency == dto.currency
        assert row.is_time_in_hours == dto.is_time_in_hours
        assert row.comment == dto.comment
        assert row.is_sum_include_vat == dto.is_sum_with_vat
        assert row.is_external is False
        responsible_person_id = await db_session_in_active_transaction.scalar(
            select(ResponsiblePerson.id).where(
                ResponsiblePerson.user_id == dto.user_id,
                ResponsiblePerson.is_archived.is_(False),
            ),
        )
        assert responsible_person_id is not None
        assert row.responsible_person_id == responsible_person_id
        assert row.loading_places_view == (
            'pytest.delivery_rates.region-1, pytest.delivery_rates.region-2, '
            'pytest.delivery_rates.railway_station-1, pytest.delivery_rates.railway_station-2'
        )
        assert {region.id for region in row.regions} == set(dto.region_ids)
        assert {railway_station.id for railway_station in row.railway_stations} == set(dto.railway_station_ids)
        assert row.directions_cost == []

    @pytest.mark.asyncio
    async def test_create__single_direction_cost_without_product_groups__creates_without_product_group_links(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_direction_cost_repo_dto_factory: Callable[..., DirectionCostRepoDTO],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        seed = delivery_rates_create_seed
        dto = delivery_rates_create_repo_input_factory(
            seed,
            direction_costs=[
                delivery_rates_direction_cost_repo_dto_factory(
                    region_id=seed.region_ids[0],
                    railway_station_id=None,
                    vehicle_type_ids=(seed.vehicle_type_ids[0],),
                    product_group_ids=[],
                ),
            ],
        )

        # act
        result = await self.repo.create(dto=dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, result.id)
        assert row is not None
        assert row.status == StatusesEnum.DRAFT
        assert row.period_start_at == dto.period_start_at
        assert row.period_end_at == dto.period_end_at
        assert row.transportation_type == dto.transportation_type
        assert row.delivery_rule == dto.delivery_rule
        assert row.time_control_type == dto.time_control_type
        assert row.currency == dto.currency
        assert row.is_time_in_hours == dto.is_time_in_hours
        assert row.comment == dto.comment
        assert row.is_sum_include_vat == dto.is_sum_with_vat
        assert row.is_external is False
        responsible_person_id = await db_session_in_active_transaction.scalar(
            select(ResponsiblePerson.id).where(
                ResponsiblePerson.user_id == dto.user_id,
                ResponsiblePerson.is_archived.is_(False),
            ),
        )
        assert responsible_person_id is not None
        assert row.responsible_person_id == responsible_person_id
        assert row.loading_places_view == (
            'pytest.delivery_rates.region-1, pytest.delivery_rates.region-2, '
            'pytest.delivery_rates.railway_station-1, pytest.delivery_rates.railway_station-2'
        )
        assert {region.id for region in row.regions} == set(dto.region_ids)
        assert {railway_station.id for railway_station in row.railway_stations} == set(dto.railway_station_ids)
        assert len(row.directions_cost) == 1
        direction_cost = row.directions_cost[0]
        dto_direction_cost = dto.direction_costs[0]
        assert direction_cost.delivery_rate_id == row.id
        assert direction_cost.region_id == dto_direction_cost.region_id
        assert direction_cost.railway_station_id == dto_direction_cost.railway_station_id
        assert {vehicle_type.id for vehicle_type in direction_cost.vehicle_types} == set(
            dto_direction_cost.vehicle_type_ids,
        )
        assert direction_cost.customer_delivery_cost == dto_direction_cost.customer_delivery_cost
        assert direction_cost.expeditor_delivery_cost == dto_direction_cost.expeditor_delivery_cost
        assert direction_cost.vat == dto_direction_cost.vat
        assert direction_cost.gross_weight == dto_direction_cost.gross_weight
        assert direction_cost.search_time == dto_direction_cost.search_time
        assert direction_cost.delivery_time == dto_direction_cost.delivery_time
        assert direction_cost.product_groups == []

    @pytest.mark.asyncio
    async def test_create__product_groups_with_filled_region_and_railway_station_ids__raises_error(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_direction_cost_repo_dto_factory: Callable[..., DirectionCostRepoDTO],
    ) -> None:
        # arrange
        seed = delivery_rates_create_seed
        dto = delivery_rates_create_repo_input_factory(
            seed,
            direction_costs=[
                delivery_rates_direction_cost_repo_dto_factory(
                    region_id=seed.region_ids[0],
                    railway_station_id=seed.railway_station_ids[0],
                    vehicle_type_ids=(seed.vehicle_type_ids[0],),
                    product_group_ids=[seed.product_group_ids[0]],
                ),
            ],
        )

        # act
        with pytest.raises(RepoException) as exc:
            await self.repo.create(dto=dto)

        # assert
        assert str(exc.value) == (
            'У каждой стоимости по направлению должно быть указано ровно одно из: регион или ЖД-станция.'
        )
        assert exc.value.code == 'DIRECTIONS_COST_EXCLUSIVE_PLACE'

    @pytest.mark.asyncio
    async def test_exists__delivery_rate_exists__returns_true(
        self,
        delivery_rates_existing_delivery_rate_id: int,
    ) -> None:
        # arrange
        delivery_rate_id = delivery_rates_existing_delivery_rate_id

        # act
        result = await self.repo.exists(id_=delivery_rate_id)

        # assert
        assert result is True

    @pytest.mark.asyncio
    async def test_exists__delivery_rate_missing__returns_false(
        self,
        delivery_rates_nonexistent_id: int,
    ) -> None:
        # arrange
        delivery_rate_id = delivery_rates_nonexistent_id

        # act
        result = await self.repo.exists(id_=delivery_rate_id)

        # assert
        assert result is False

    @pytest.mark.asyncio
    async def test_update__full_valid_dto__updates_delivery_rate_with_all_relations(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_update_repo_input_factory: Callable[..., UpdateDeliveryRateRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        create_dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed)
        create_result = await self.repo.create(dto=create_dto)
        update_dto = delivery_rates_update_repo_input_factory(
            delivery_rates_create_seed,
            create_result.id,
        )

        # act
        await self.repo.update(dto=update_dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, create_result.id)
        assert row is not None
        assert row.period_start_at == update_dto.period_start_at
        assert row.period_end_at == update_dto.period_end_at
        assert row.transportation_type == update_dto.transportation_type
        assert row.delivery_rule == update_dto.delivery_rule
        assert row.time_control_type == update_dto.time_control_type
        assert row.currency == update_dto.currency
        assert row.is_time_in_hours == update_dto.is_time_in_hours
        assert row.comment == update_dto.comment
        assert row.is_sum_include_vat == update_dto.is_sum_with_vat
        assert row.loading_places_view == (
            'pytest.delivery_rates.region-1, pytest.delivery_rates.region-2, '
            'pytest.delivery_rates.railway_station-1, pytest.delivery_rates.railway_station-2'
        )
        assert {region.id for region in row.regions} == set(update_dto.region_ids)
        assert {railway_station.id for railway_station in row.railway_stations} == set(update_dto.railway_station_ids)
        assert len(row.directions_cost) == len(update_dto.direction_costs)
        directions_cost_by_key = {
            (
                direction_cost.region_id,
                direction_cost.railway_station_id,
                tuple(sorted(vehicle_type.id for vehicle_type in direction_cost.vehicle_types)),
            ): direction_cost
            for direction_cost in row.directions_cost
        }
        for dto_direction_cost in update_dto.direction_costs:
            direction_cost = directions_cost_by_key[
                (
                    dto_direction_cost.region_id,
                    dto_direction_cost.railway_station_id,
                    tuple(sorted(dto_direction_cost.vehicle_type_ids)),
                )
            ]
            assert direction_cost.delivery_rate_id == row.id
            assert direction_cost.customer_delivery_cost == dto_direction_cost.customer_delivery_cost
            assert direction_cost.expeditor_delivery_cost == dto_direction_cost.expeditor_delivery_cost
            assert direction_cost.vat == dto_direction_cost.vat
            assert direction_cost.gross_weight == dto_direction_cost.gross_weight
            assert direction_cost.search_time == dto_direction_cost.search_time
            assert direction_cost.delivery_time == dto_direction_cost.delivery_time
            assert {product_group.id for product_group in direction_cost.product_groups} == set(
                dto_direction_cost.product_group_ids,
            )

    @pytest.mark.asyncio
    async def test_update__empty_region_ids__updates_delivery_rate_without_region_links(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_update_repo_input_factory: Callable[..., UpdateDeliveryRateRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        create_dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed)
        create_result = await self.repo.create(dto=create_dto)
        update_dto = delivery_rates_update_repo_input_factory(
            delivery_rates_create_seed,
            create_result.id,
            region_ids=[],
        )

        # act
        await self.repo.update(dto=update_dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, create_result.id)
        assert row is not None
        assert row.regions == []
        assert {railway_station.id for railway_station in row.railway_stations} == set(update_dto.railway_station_ids)
        assert row.loading_places_view == (
            'pytest.delivery_rates.railway_station-1, pytest.delivery_rates.railway_station-2'
        )

    @pytest.mark.asyncio
    async def test_update__empty_railway_station_ids__updates_delivery_rate_without_railway_station_links(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_update_repo_input_factory: Callable[..., UpdateDeliveryRateRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        create_dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed)
        create_result = await self.repo.create(dto=create_dto)
        update_dto = delivery_rates_update_repo_input_factory(
            delivery_rates_create_seed,
            create_result.id,
            railway_station_ids=[],
        )

        # act
        await self.repo.update(dto=update_dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, create_result.id)
        assert row is not None
        assert {region.id for region in row.regions} == set(update_dto.region_ids)
        assert row.railway_stations == []
        assert row.loading_places_view == 'pytest.delivery_rates.region-1, pytest.delivery_rates.region-2'

    @pytest.mark.asyncio
    async def test_update__without_direction_costs__updates_delivery_rate_without_direction_cost_rows(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_update_repo_input_factory: Callable[..., UpdateDeliveryRateRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        create_dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed)
        create_result = await self.repo.create(dto=create_dto)
        update_dto = delivery_rates_update_repo_input_factory(
            delivery_rates_create_seed,
            create_result.id,
            direction_costs=[],
        )

        # act
        await self.repo.update(dto=update_dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, create_result.id)
        assert row is not None
        assert row.directions_cost == []

    @pytest.mark.asyncio
    async def test_update__single_direction_cost_without_product_groups__updates_without_product_group_links(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_update_repo_input_factory: Callable[..., UpdateDeliveryRateRepoInput],
        delivery_rates_direction_cost_repo_dto_factory: Callable[..., DirectionCostRepoDTO],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        seed = delivery_rates_create_seed
        create_dto = delivery_rates_create_repo_input_factory(seed)
        create_result = await self.repo.create(dto=create_dto)
        update_dto = delivery_rates_update_repo_input_factory(
            seed,
            create_result.id,
            direction_costs=[
                delivery_rates_direction_cost_repo_dto_factory(
                    region_id=seed.region_ids[0],
                    railway_station_id=None,
                    vehicle_type_ids=(seed.vehicle_type_ids[0],),
                    product_group_ids=[],
                ),
            ],
        )

        # act
        await self.repo.update(dto=update_dto)

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, create_result.id)
        assert row is not None
        assert len(row.directions_cost) == 1
        assert row.directions_cost[0].product_groups == []

    @pytest.mark.asyncio
    async def test_update__product_groups_with_filled_region_and_railway_station_ids__raises_error(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_update_repo_input_factory: Callable[..., UpdateDeliveryRateRepoInput],
        delivery_rates_direction_cost_repo_dto_factory: Callable[..., DirectionCostRepoDTO],
    ) -> None:
        # arrange
        seed = delivery_rates_create_seed
        create_dto = delivery_rates_create_repo_input_factory(seed)
        create_result = await self.repo.create(dto=create_dto)
        update_dto = delivery_rates_update_repo_input_factory(
            seed,
            create_result.id,
            direction_costs=[
                delivery_rates_direction_cost_repo_dto_factory(
                    region_id=seed.region_ids[0],
                    railway_station_id=seed.railway_station_ids[0],
                    vehicle_type_ids=(seed.vehicle_type_ids[0],),
                    product_group_ids=[seed.product_group_ids[0]],
                ),
            ],
        )

        # act
        with pytest.raises(RepoException) as exc:
            await self.repo.update(dto=update_dto)

        # assert
        assert str(exc.value) == (
            'У каждой стоимости по направлению должно быть указано ровно одно из: регион или ЖД-станция.'
        )
        assert exc.value.code == 'DIRECTIONS_COST_EXCLUSIVE_PLACE'

    @pytest.mark.parametrize('status', [StatusEnum.DRAFT, StatusEnum.ACTIVE, StatusEnum.EXPIRED])
    @pytest.mark.asyncio
    async def test_change_status__valid_dto__updates_delivery_rate_status(
        self,
        delivery_rates_create_seed: object,
        delivery_rates_create_repo_input_factory: Callable[..., CreateDeliveryRateRepoInput],
        delivery_rates_change_status_repo_input_factory: Callable[..., ChangeDeliveryRateStatusRepoInput],
        db_session_in_active_transaction: AsyncSession,
        status: StatusEnum,
    ) -> None:
        # arrange
        create_dto = delivery_rates_create_repo_input_factory(delivery_rates_create_seed)
        create_result = await self.repo.create(dto=create_dto)
        change_status_dto = delivery_rates_change_status_repo_input_factory(
            create_result.id,
            status=status,
        )

        # act
        result = await self.repo.change_status(dto=change_status_dto)

        # assert
        assert result == ChangeDeliveryRateStatusRepoOutput(
            id=create_result.id,
            guid=create_result.guid,
            status=status,
        )
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, create_result.id)
        assert row is not None
        assert row.status == status

    @pytest.mark.asyncio
    async def test_expire_delivery_rates__active_with_past_period_end__returns_ids_and_updates_status_to_expired(
        self,
        delivery_rates_responsible_person_id: int,
        delivery_rates_delivery_rate_insert: Callable[..., Awaitable[int]],
        delivery_rates_expire_past_period_end_at: dt.datetime,
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        delivery_rate_id = await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.ACTIVE,
            period_end_at=delivery_rates_expire_past_period_end_at,
        )

        # act
        result = await self.repo.expire_delivery_rates()

        # assert
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, delivery_rate_id)
        assert row is not None
        assert result == [ExpireDeliveryRateRepoOutput(id=delivery_rate_id, guid=row.guid)]
        assert row.status == StatusesEnum.EXPIRED

    @pytest.mark.asyncio
    async def test_expire_delivery_rates__active_with_future_period_end__returns_empty_list_and_keeps_active(
        self,
        delivery_rates_responsible_person_id: int,
        delivery_rates_delivery_rate_insert: Callable[..., Awaitable[int]],
        delivery_rates_expire_future_period_end_at: dt.datetime,
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        delivery_rate_id = await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.ACTIVE,
            period_end_at=delivery_rates_expire_future_period_end_at,
        )

        # act
        result = await self.repo.expire_delivery_rates()

        # assert
        assert result == []
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, delivery_rate_id)
        assert row is not None
        assert row.status == StatusesEnum.ACTIVE

    @pytest.mark.asyncio
    async def test_expire_delivery_rates__active_with_null_period_end__returns_empty_list_and_keeps_active(
        self,
        delivery_rates_responsible_person_id: int,
        delivery_rates_delivery_rate_insert: Callable[..., Awaitable[int]],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        delivery_rate_id = await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.ACTIVE,
            period_end_at=None,
        )

        # act
        result = await self.repo.expire_delivery_rates()

        # assert
        assert result == []
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, delivery_rate_id)
        assert row is not None
        assert row.status == StatusesEnum.ACTIVE

    @pytest.mark.asyncio
    async def test_expire_delivery_rates__draft_with_past_period_end__returns_empty_list_and_keeps_draft(
        self,
        delivery_rates_responsible_person_id: int,
        delivery_rates_delivery_rate_insert: Callable[..., Awaitable[int]],
        delivery_rates_expire_past_period_end_at: dt.datetime,
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        delivery_rate_id = await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.DRAFT,
            period_end_at=delivery_rates_expire_past_period_end_at,
        )

        # act
        result = await self.repo.expire_delivery_rates()

        # assert
        assert result == []
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, delivery_rate_id)
        assert row is not None
        assert row.status == StatusesEnum.DRAFT

    @pytest.mark.asyncio
    async def test_expire_delivery_rates__draft_with_null_period_end__returns_empty_list_and_keeps_draft(
        self,
        delivery_rates_responsible_person_id: int,
        delivery_rates_delivery_rate_insert: Callable[..., Awaitable[int]],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        delivery_rate_id = await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.DRAFT,
            period_end_at=None,
        )

        # act
        result = await self.repo.expire_delivery_rates()

        # assert
        assert result == []
        row = await self.fetch_delivery_rate(db_session_in_active_transaction, delivery_rate_id)
        assert row is not None
        assert row.status == StatusesEnum.DRAFT

    @pytest.mark.asyncio
    async def test_expire_delivery_rates__mixed_delivery_rates__expires_only_eligible_active_with_past_period_end(
        self,
        delivery_rates_responsible_person_id: int,
        delivery_rates_delivery_rate_insert: Callable[..., Awaitable[int]],
        delivery_rates_expire_past_period_end_at: dt.datetime,
        delivery_rates_expire_future_period_end_at: dt.datetime,
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        eligible_delivery_rate_id = await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.ACTIVE,
            period_end_at=delivery_rates_expire_past_period_end_at,
        )
        await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.ACTIVE,
            period_end_at=delivery_rates_expire_future_period_end_at,
        )
        await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.ACTIVE,
            period_end_at=None,
        )
        draft_with_past_period_end_id = await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.DRAFT,
            period_end_at=delivery_rates_expire_past_period_end_at,
        )
        draft_with_null_period_end_id = await delivery_rates_delivery_rate_insert(
            responsible_person_id=delivery_rates_responsible_person_id,
            status=StatusesEnum.DRAFT,
            period_end_at=None,
        )

        # act
        result = await self.repo.expire_delivery_rates()

        # assert
        eligible_row = await self.fetch_delivery_rate(db_session_in_active_transaction, eligible_delivery_rate_id)
        assert eligible_row is not None
        assert result == [ExpireDeliveryRateRepoOutput(id=eligible_delivery_rate_id, guid=eligible_row.guid)]
        draft_with_past_period_end_row = await self.fetch_delivery_rate(
            db_session_in_active_transaction,
            draft_with_past_period_end_id,
        )
        draft_with_null_period_end_row = await self.fetch_delivery_rate(
            db_session_in_active_transaction,
            draft_with_null_period_end_id,
        )
        assert eligible_row is not None
        assert eligible_row.status == StatusesEnum.EXPIRED
        assert draft_with_past_period_end_row is not None
        assert draft_with_past_period_end_row.status == StatusesEnum.DRAFT
        assert draft_with_null_period_end_row is not None
        assert draft_with_null_period_end_row.status == StatusesEnum.DRAFT
