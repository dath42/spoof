from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetGeographicRuleRepoInput(RepoInput):
    id: int


@dataclass(frozen=True)
class GetGeographicRuleParentsRepoInput(RepoInput):
    max_nesting_depth: int


@dataclass(frozen=True)
class GeographicRuleParentRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GeographicRuleDeliveryPlaceRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GeographicRuleRepoOutput(RepoOutput):
    id: int
    name: str
    priority: int
    polygon: tuple[tuple[str, str]]
    is_archived: bool
    delivery_place: GeographicRuleDeliveryPlaceRepoDTO
    parent: GeographicRuleParentRepoDTO | None


@dataclass(frozen=True)
class GeographicRuleParentDTO:
    id: int
    name: str
    children: tuple[GeographicRuleParentDTO, ...]


@dataclass(frozen=True)
class GeographicRuleParentsRepoOutput(RepoOutput):
    parents: tuple[GeographicRuleParentDTO, ...]
