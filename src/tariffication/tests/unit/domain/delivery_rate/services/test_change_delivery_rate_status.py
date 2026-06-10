from __future__ import annotations

from collections.abc import Callable

import pytest

from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesInMemoryRepo
from src.tariffication.domain.delivery_rate.services.change_status.argument import ChangeDeliveryRateStatusArgument
from src.tariffication.domain.delivery_rate.services.change_status.domain_event import (
    DeliveryRateStatusChangedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.change_status.service import ChangeDeliveryRateStatusDomainService


class TestChangeDeliveryRateStatusDomainService:
    @pytest.fixture(autouse=True)
    def setup(self, change_delivery_rate_status_domain_service: ChangeDeliveryRateStatusDomainService):
        self.service = change_delivery_rate_status_domain_service

    @pytest.mark.asyncio
    async def test_execute__valid_argument__passes_expected_dto_to_repo(
        self,
        delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
        change_delivery_rate_status_argument: ChangeDeliveryRateStatusArgument,
    ) -> None:
        # arrange
        argument = change_delivery_rate_status_argument

        # act
        await self.service.execute(argument)

        # assert
        assert len(delivery_rates_in_memory_repo_with_existing_delivery_rate.changed_status_objects) == 1
        repo_dto = next(
            iter(delivery_rates_in_memory_repo_with_existing_delivery_rate.changed_status_objects[-1].values()),
        )
        assert repo_dto.id == argument.id
        assert repo_dto.status == argument.status

    @pytest.mark.asyncio
    async def test_execute__valid_argument__returns_domain_result_with_id_status_event_and_message(
        self,
        delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
        change_delivery_rate_status_argument: ChangeDeliveryRateStatusArgument,
    ) -> None:
        # arrange
        argument = change_delivery_rate_status_argument
        repo_output = delivery_rates_in_memory_repo_with_existing_delivery_rate._stored_outputs[argument.id]

        # act
        domain_result = await self.service.execute(argument)

        # assert
        assert len(domain_result.events) == 1
        assert isinstance(domain_result.events[0], DeliveryRateStatusChangedDomainEvent)
        domain_event = domain_result.events[0]
        assert domain_event.guid == repo_output.guid
        assert domain_event.status == argument.status
        assert domain_result.message == f'Изменен статус тарифа доставки {argument.id}'

    @pytest.mark.asyncio
    async def test_execute__delivery_rate_not_exist__raises_not_found_exception(
        self,
        change_delivery_rate_status_domain_service_factory: Callable[..., ChangeDeliveryRateStatusDomainService],
        change_delivery_rate_status_argument_factory: Callable[..., ChangeDeliveryRateStatusArgument],
    ) -> None:
        # arrange
        service = change_delivery_rate_status_domain_service_factory(is_exists=False)
        argument = change_delivery_rate_status_argument_factory(id=1)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Тариф доставки не найден.'
        assert exc_info.value.code == 'DELIVERY_RATE_EXISTS'
        assert len(service.repo.changed_status_objects) == 0
