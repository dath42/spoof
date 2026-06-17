from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument
from src.tariffication.domain.enums import VehicleTypesEnum


@dataclass(frozen=True)
class UpdateAdditionalTransportExpenseArgument(Argument):
    id: int
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_archived: bool
    vehicle_type: VehicleTypesEnum
