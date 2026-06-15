from dataclasses import dataclass
from uuid import UUID

from src.shared_kernel.application.command import Command
from src.tariffication.domain.additional_transport_expenses.services.create.argument import (
    CreateAdditionalTransportExpenseArgument,
)
from src.tariffication.domain.enums import VehicleTypesEnum


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseCommand(Command):
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_external: bool
    is_archived: bool | None
    guid: UUID | None
    vehicle_type: VehicleTypesEnum

    def to_argument(self) -> CreateAdditionalTransportExpenseArgument:
        return CreateAdditionalTransportExpenseArgument(
            name=self.name,
            parent_id=self.parent_id,
            nomenclature_id=self.nomenclature_id,
            is_delivery_rate=self.is_delivery_rate,
            vehicle_type=self.vehicle_type,
            is_external=self.is_external,
            is_archived=self.is_archived,
            guid=self.guid,
        )
