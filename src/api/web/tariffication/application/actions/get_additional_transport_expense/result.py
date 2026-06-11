from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.api.web.tariffication.common_enums import VEHICLE_TYPE_DOMAIN_ENUM_TO_SCHEMA_ENUM, VehicleTypeEnum
from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
        GetAdditionalTransportExpenseRepoOutput,
    )


@dataclass(frozen=True)
class AdditionalTransportExpenseParentResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class AdditionalTransportExpenseNomenclatureResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetAdditionalTransportExpenseResult(Result):
    id: int
    name: str
    parent: AdditionalTransportExpenseParentResultDTO | None
    nomenclature: AdditionalTransportExpenseNomenclatureResultDTO | None
    is_delivery_rate: bool | None
    vehicle_type: VehicleTypeEnum
    is_archived: bool

    @classmethod
    def from_repo_dto(cls, dto: GetAdditionalTransportExpenseRepoOutput) -> GetAdditionalTransportExpenseResult:
        return cls(
            id=dto.id,
            name=dto.name,
            parent=AdditionalTransportExpenseParentResultDTO(
                id=dto.parent.id,
                name=dto.parent.name,
            )
            if dto.parent
            else None,
            nomenclature=AdditionalTransportExpenseNomenclatureResultDTO(
                id=dto.nomenclature.id,
                name=dto.nomenclature.name,
            )
            if dto.nomenclature
            else None,
            is_delivery_rate=dto.is_delivery_rate,
            vehicle_type=VEHICLE_TYPE_DOMAIN_ENUM_TO_SCHEMA_ENUM[dto.vehicle_type],
            is_archived=dto.is_archived,
        )
