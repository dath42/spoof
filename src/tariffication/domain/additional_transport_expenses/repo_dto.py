from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput
from src.tariffication.domain.enums import VehicleTypesEnum


@dataclass(frozen=True)
class CheckAdditionalTransportExpenseExistsRepoInput(RepoInput):
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    vehicle_type: VehicleTypesEnum
    exclude_id: int | None = None


@dataclass(frozen=True)
class CheckAdditionalTransportExpenseExistsRepoOutput(RepoOutput):
    is_exist: bool
    present_ids: tuple[int, ...]


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseRepoInput(RepoInput):
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_external: bool
    is_archived: bool
    guid: UUID
    vehicle_type: VehicleTypesEnum


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseRepoOutput(RepoOutput):
    id: int
    created_at: datetime
    updated_at: datetime
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_external: bool
    is_archived: bool
    guid: UUID
    vehicle_type: VehicleTypesEnum


@dataclass(frozen=True)
class UpdateAdditionalTransportExpenseRepoInput(RepoInput):
    id: int
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_archived: bool
    vehicle_type: VehicleTypesEnum


@dataclass(frozen=True)
class UpdateAdditionalTransportExpenseRepoOutput(RepoOutput):
    id: int
    created_at: datetime
    updated_at: datetime
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_external: bool
    is_archived: bool
    guid: UUID
    vehicle_type: VehicleTypesEnum


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseParentRepoInput(RepoInput):
    name: str
    guid: UUID
    parent_id: int | None
    nested_depth: int


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseParentRepoOutput(RepoOutput):
    id: int
    name: str
    guid: UUID
    parent_id: int | None
    nested_depth: int
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ParentFlatChildUpdateRepoDTO:
    id: int
    nested_depth: int


@dataclass(frozen=True)
class UpdateAdditionalTransportExpenseParentRepoInput(RepoInput):
    id: int
    name: str
    parent_id: int | None
    nested_depth: int
    flat_children_updates: tuple[ParentFlatChildUpdateRepoDTO, ...]


@dataclass(frozen=True)
class UpdateAdditionalTransportExpenseParentRepoOutput(RepoOutput):
    id: int
    name: str
    guid: UUID
    parent_id: int | None
    nested_depth: int
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ParentFlatChildRepoDTO:
    id: int
    name: str
    nested_depth: int


@dataclass(frozen=True)
class GetParentRepoOutput(RepoOutput):
    id: int
    name: str
    nested_depth: int
    flat_children: tuple[ParentFlatChildRepoDTO, ...]
