from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.domain.dto.repo_dto import RepoOutput


@dataclass(frozen=True)
class RailwayStationParentRepoDTO:
    id: int
    name: str
    children: list[RailwayStationParentRepoDTO]


@dataclass(frozen=True)
class GetRailwayStationParentsRepoOutput(RepoOutput):
    parents: list[RailwayStationParentRepoDTO]
