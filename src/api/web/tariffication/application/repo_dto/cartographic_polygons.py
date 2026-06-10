from __future__ import annotations

from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_cartographic_polygons.sorting_enum import (
    CartographicPolygonsSortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetCartographicPolygonRepoInput(RepoInput):
    id: int


@dataclass(frozen=True)
class GetCartographicPolygonParentsRepoInput(RepoInput):
    max_nesting_depth: int


@dataclass(frozen=True)
class GetCartographicPolygonsRepoInput(RepoInput):
    parent_id: int | None
    search_str: str | None
    is_archived: bool | None
    region_id: int | None
    sort_fields: tuple[CartographicPolygonsSortingEnum] | None
    pagination: PageSizePagination


@dataclass(frozen=True)
class CartographicPolygonParentRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class CartographicPolygonDeliveryPlaceRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class CartographicPolygonRepoOutput(RepoOutput):
    id: int
    name: str
    priority: int
    polygon: tuple[tuple[str, str]]
    is_archived: bool
    delivery_place: CartographicPolygonDeliveryPlaceRepoDTO
    parent: CartographicPolygonParentRepoDTO | None


@dataclass(frozen=True)
class CartographicPolygonParentDTO:
    id: int
    name: str
    children: tuple[CartographicPolygonParentDTO, ...]


@dataclass(frozen=True)
class CartographicPolygonParentsRepoOutput(RepoOutput):
    parents: tuple[CartographicPolygonParentDTO, ...]


@dataclass(frozen=True)
class CartographicPolygonForListRepoDTO:
    id: int
    name: str
    priority: int
    is_archived: bool
    delivery_place: CartographicPolygonDeliveryPlaceRepoDTO


@dataclass(frozen=True)
class CartographicPolygonsRepoOutput(RepoOutput):
    cartographic_polygons: tuple[CartographicPolygonForListRepoDTO, ...]
    total_count: int
