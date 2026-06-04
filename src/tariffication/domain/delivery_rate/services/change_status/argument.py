from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument
from src.tariffication.domain.enums import StatusesEnum


@dataclass(frozen=True)
class ChangeDeliveryRateStatusArgument(Argument):
    id: int
    status: StatusesEnum
