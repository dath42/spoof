from __future__ import annotations

import uuid

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.shared_kernel.application.exceptions import InvalidCommandException
from src.tariffication.adapters.outbox.events.delivery_rate_updated import DeliveryRateUpdatedOutboxEventSchema
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesInMemoryRepo
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.action import UpdateDeliveryRateAction
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.command import UpdateDeliveryRateCommand
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.service import UpdateDeliveryRateDomainService
from src.tariffication.domain.enums import StatusesEnum


class TestUpdateDeliveryRateAction:
    @pytest.fixture(autouse=True)
    def setup(self, update_delivery_rate_action: UpdateDeliveryRateAction):
        self.action = update_delivery_rate_action

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__persists_repo_and_saves_outbox_event(
        self,
        update_delivery_rate_command: UpdateDeliveryRateCommand,
        delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
        in_memory_outbox: InMemoryOutbox,
    ) -> None:
        # arrange
        cmd = update_delivery_rate_command
        repo = delivery_rates_in_memory_repo_with_existing_delivery_rate

        # act
        with correlation_id_scope(uuid.uuid4()):
            await self.action.execute_command(cmd)

        # assert
        assert len(repo.updated_objects) == 1
        repo_dto = next(
            iter(repo.updated_objects[-1].values()),
        )
        assert repo_dto.id == cmd.id
        assert repo_dto.railway_station_ids == cmd.railway_station_ids
        assert repo_dto.region_ids == cmd.region_ids
        assert repo_dto.period_start_at == cmd.period.start_at
        assert repo_dto.period_end_at == cmd.period.end_at
        assert repo_dto.time_control_type == cmd.time_control_type
        assert repo_dto.delivery_rule == cmd.delivery_rule
        assert repo_dto.transportation_type == cmd.transportation_type
        assert repo_dto.currency == cmd.currency
        assert repo_dto.is_sum_with_vat == cmd.is_sum_with_vat
        assert repo_dto.is_time_in_hours == cmd.is_time_in_hours
        assert repo_dto.comment == cmd.comment
        assert len(repo_dto.direction_costs) == len(cmd.direction_costs)
        for repo_direction_cost, command_direction_cost in zip(
            repo_dto.direction_costs,
            cmd.direction_costs,
            strict=True,
        ):
            assert repo_direction_cost.region_id == command_direction_cost.region_id
            assert repo_direction_cost.railway_station_id == command_direction_cost.railway_station_id
            assert repo_direction_cost.vehicle_type_ids == command_direction_cost.vehicle_type_ids
            assert repo_direction_cost.product_group_ids == command_direction_cost.product_group_ids
            assert repo_direction_cost.customer_delivery_cost == command_direction_cost.customer_delivery_cost
            assert repo_direction_cost.expeditor_delivery_cost == command_direction_cost.expeditor_delivery_cost
            assert repo_direction_cost.vat == command_direction_cost.vat
            assert repo_direction_cost.gross_weight == command_direction_cost.gross_weight
            assert repo_direction_cost.search_time == command_direction_cost.search_time
            assert repo_direction_cost.delivery_time == command_direction_cost.delivery_time

        repo_output = repo.last_output
        assert repo_output is not None
        assert repo_output.id == cmd.id
        assert repo_output.guid is not None
        assert repo_output.status == StatusesEnum.DRAFT
        assert repo_output.transportation_type == cmd.transportation_type
        assert repo_output.period_start_at == cmd.period.start_at
        assert repo_output.period_end_at == cmd.period.end_at
        assert repo_output.delivery_rule == cmd.delivery_rule
        assert repo_output.time_control_type == cmd.time_control_type
        assert repo_output.currency == cmd.currency
        assert repo_output.is_sum_with_vat == cmd.is_sum_with_vat
        assert repo_output.is_time_in_hours == cmd.is_time_in_hours
        assert repo_output.comment == cmd.comment
        assert repo_output.responsible_person_guid is not None
        assert len(repo_output.region_guids) == len(cmd.region_ids)
        assert len(repo_output.railway_station_guids) == len(cmd.railway_station_ids)
        assert len(repo_output.direction_costs) == len(cmd.direction_costs)
        for repo_direction_cost, command_direction_cost in zip(
            repo_output.direction_costs,
            cmd.direction_costs,
            strict=True,
        ):
            assert repo_direction_cost.id is not None
            assert (repo_direction_cost.region_guid is not None) == (command_direction_cost.region_id is not None)
            assert (repo_direction_cost.railway_station_guid is not None) == (
                command_direction_cost.railway_station_id is not None
            )
            assert len(repo_direction_cost.vehicle_type_guids) == len(command_direction_cost.vehicle_type_ids)
            assert len(repo_direction_cost.product_group_guids) == len(command_direction_cost.product_group_ids)
            assert repo_direction_cost.customer_delivery_cost == command_direction_cost.customer_delivery_cost
            assert repo_direction_cost.expeditor_delivery_cost == command_direction_cost.expeditor_delivery_cost
            assert repo_direction_cost.vat == command_direction_cost.vat
            assert repo_direction_cost.gross_weight == command_direction_cost.gross_weight
            assert repo_direction_cost.search_time == command_direction_cost.search_time
            assert repo_direction_cost.delivery_time == command_direction_cost.delivery_time

        async with in_memory_outbox._lock:
            assert len(in_memory_outbox._events) == 1
            outbox_event = next(iter(in_memory_outbox._events.values()))

        assert outbox_event.name == 'delivery_rate_updated'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        domain_event = UpdateDeliveryRateDomainService._build_domain_event_from_repo_dto(repo_dto=repo_output)
        assert outbox_event.payload == DeliveryRateUpdatedOutboxEventSchema.from_event(
            domain_event,
        ).data.model_dump(serialize_as_any=True)

    @pytest.mark.asyncio
    async def test_execute_command__direction_cost_has_both_region_and_railway_station__raises_exception(
        self,
        update_delivery_rate_command_with_both_region_and_railway_station_in_direction_cost: UpdateDeliveryRateCommand,
        delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
        in_memory_outbox: InMemoryOutbox,
    ) -> None:
        # arrange
        cmd = update_delivery_rate_command_with_both_region_and_railway_station_in_direction_cost

        # act
        with pytest.raises(InvalidCommandException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == (
            'У каждой стоимости по направлению должно быть указано ровно одно из: регион или ЖД-станция.'
        )
        assert exc_info.value.code == 'DIRECTIONS_COST_EXCLUSIVE_PLACE'
        assert len(delivery_rates_in_memory_repo_with_existing_delivery_rate.updated_objects) == 0
        async with in_memory_outbox._lock:
            assert len(in_memory_outbox._events) == 0
