from __future__ import annotations

from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_railway_stations.sorting_enum import (
    GetRailwayStationsSortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class RailwayStationParentRepoDTO:
    id: int
    name: str
    children: list[RailwayStationParentRepoDTO]


@dataclass(frozen=True)
class GetRailwayStationParentsRepoOutput(RepoOutput):
    parents: list[RailwayStationParentRepoDTO]


@dataclass(frozen=True)
class RailwayStationRepoDTO:
    id: int
    name: str
    esr_code: str


@dataclass(frozen=True)
class GetRailwayStationsRepoOutput(RepoOutput):
    railway_stations: tuple[RailwayStationRepoDTO, ...]
    total_count: int


@dataclass(frozen=True)
class GetRailwayStationsRepoInput(RepoInput):
    parent_id: int | None
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[GetRailwayStationsSortingEnum, ...] | None
