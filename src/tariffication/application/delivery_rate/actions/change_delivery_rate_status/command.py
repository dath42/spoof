from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.tariffication.domain.delivery_rate.services.change_status.argument import ChangeDeliveryRateStatusArgument
from src.tariffication.domain.enums import StatusesEnum


@dataclass(frozen=True)
class ChangeDeliveryRateStatusCommand(Command):
    id: int
    status: StatusesEnum

    def to_argument(self) -> ChangeDeliveryRateStatusArgument:
        return ChangeDeliveryRateStatusArgument(
            id=self.id,
            status=self.status,
        )
