from dataclasses import dataclass
from uuid import UUID

from src.shared_kernel.domain.argument import Argument
from src.tariffication.domain.enums import VehicleTypesEnum


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseArgument(Argument):
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_external: bool
    is_archived: bool | None
    guid: UUID | None
    vehicle_type: VehicleTypesEnum
