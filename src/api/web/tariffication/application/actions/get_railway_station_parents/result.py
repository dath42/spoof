from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class RailwayStationParentDTO:
    id: int
    name: str
    children: list[RailwayStationParentDTO]


@dataclass(frozen=True)
class GetRailwayStationParentsResult(Result):
    parents: list[RailwayStationParentDTO]
