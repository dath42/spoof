from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.delivery_rate.repo import DeliveryRatesAbstractRepo
from src.tariffication.domain.delivery_rate.repo_dto import ChangeDeliveryRateStatusRepoInput
from src.tariffication.domain.delivery_rate.services.change_status.argument import ChangeDeliveryRateStatusArgument
from src.tariffication.domain.delivery_rate.services.change_status.domain_event import (
    DeliveryRateStatusChangedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.change_status.result import ChangeDeliveryRateStatusDomainResult
from src.tariffication.domain.delivery_rate.services.rules import DeliveryRateExists


class ChangeDeliveryRateStatusDomainService(AbstractDomainService[DeliveryRatesAbstractRepo]):
    """Изменение статуса тарифа доставки"""

    async def execute(self, argument: ChangeDeliveryRateStatusArgument) -> ChangeDeliveryRateStatusDomainResult:
        await self.check_rule(rule=DeliveryRateExists(id_=argument.id, repo=self.repo))

        result = await self.repo.change_status(
            dto=ChangeDeliveryRateStatusRepoInput(id=argument.id, status=argument.status),
        )

        return ChangeDeliveryRateStatusDomainResult(
            data=None,
            events=[DeliveryRateStatusChangedDomainEvent(guid=result.guid, status=result.status)],
            message=f'Изменен статус тарифа доставки {result.id}',
        )
