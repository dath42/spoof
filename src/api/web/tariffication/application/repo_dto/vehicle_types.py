from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from src.api.web.tariffication.application.actions.get_vehicle_types.sorting_enum import VehicleTypeSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput
from src.tariffication.domain.enums import (
    BodyTypesEnum,
    LiftingCapacityTypesEnum,
    VehicleTypesEnum,
)


@dataclass(frozen=True)
class VehicleTypeRepoOutputDTO:
    id: int
    name: str
    body_type: BodyTypesEnum
    volume: Decimal
    volume_uom: str
    lifting_capacity: Decimal
    lifting_capacity_uom: str
    is_delivery_allowed: bool
    is_pickup_allowed: bool
    is_manipulator: bool
    load_capacity_type: LiftingCapacityTypesEnum
    vehicle_type: VehicleTypesEnum
    is_archived: bool = False


@dataclass(frozen=True)
class GetVehicleTypesRepoInput(RepoInput):
    vehicle_type: VehicleTypesEnum
    pagination: PageSizePagination
    search_str: str | None = None
    body_types: tuple[BodyTypesEnum, ...] = ()
    sort_fields: tuple[VehicleTypeSortingEnum, ...] | None = None


@dataclass(frozen=True)
class GetVehicleTypesRepoOutput(RepoOutput):
    vehicle_types: list[VehicleTypeRepoOutputDTO]
    total_count: int
