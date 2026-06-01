from dataclasses import dataclass

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetGeographicRuleRepoInput(RepoInput):
    id: int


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
