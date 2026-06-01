from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from src.api.web.tariffication.common_enums import BodyTypeEnum, LoadCapacityTypeEnum
from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class VehicleTypeResultDTO:
    id: int
    name: str
    body_type: BodyTypeEnum
    volume: Decimal
    volume_uom: str
    lifting_capacity: Decimal
    lifting_capacity_uom: str
    is_delivery_allowed: bool
    is_pickup_allowed: bool
    is_manipulator: bool
    load_capacity_type: LoadCapacityTypeEnum


@dataclass(frozen=True)
class GetVehicleTypesResult(Result):
    vehicle_types: list[VehicleTypeResultDTO]
    total_count: int
