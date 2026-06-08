from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.delivery_rate.repo import DeliveryRatesAbstractRepo
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.argument import ExpireDeliveryRatesArgument
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.domain_event import (
    DeliveryRateExpiredDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.result import ExpireDeliveryRatesDomainResult


class ExpireDeliveryRatesDomainService(AbstractDomainService[DeliveryRatesAbstractRepo]):
    async def execute(self, argument: ExpireDeliveryRatesArgument) -> ExpireDeliveryRatesDomainResult:
        result = await self.repo.expire_delivery_rates()
        expired_ids = [delivery_rate.id for delivery_rate in result]
        return ExpireDeliveryRatesDomainResult(
            data=None,
            events=[DeliveryRateExpiredDomainEvent(guid=delivery_rate.guid) for delivery_rate in result],
            message=f'Истекли тарифы доставки ids={expired_ids}' if expired_ids else 'Нет истекших тарифов доставки',
        )
