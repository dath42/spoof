from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.tariffication.domain.additional_transport_expenses.services.update.argument import (
    UpdateAdditionalTransportExpenseArgument,
)
from src.tariffication.domain.enums import VehicleTypesEnum


@dataclass(frozen=True)
class UpdateAdditionalTransportExpenseCommand(Command):
    id: int
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_archived: bool
    vehicle_type: VehicleTypesEnum

    def to_argument(self) -> UpdateAdditionalTransportExpenseArgument:
        return UpdateAdditionalTransportExpenseArgument(
            id=self.id,
            name=self.name,
            parent_id=self.parent_id,
            nomenclature_id=self.nomenclature_id,
            is_delivery_rate=self.is_delivery_rate,
            is_archived=self.is_archived,
            vehicle_type=self.vehicle_type,
        )
