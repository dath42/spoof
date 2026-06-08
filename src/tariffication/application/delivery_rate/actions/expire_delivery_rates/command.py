from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.argument import ExpireDeliveryRatesArgument


@dataclass(frozen=True)
class ExpireDeliveryRatesCommand(Command):
    pass

    def to_argument(self) -> ExpireDeliveryRatesArgument:
        return ExpireDeliveryRatesArgument()
