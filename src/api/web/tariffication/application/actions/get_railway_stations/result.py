from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class RailwayStationDTO:
    id: int
    name: str
    esr_code: str


@dataclass(frozen=True)
class GetRailwayStationsResult(Result):
    railway_stations: tuple[RailwayStationDTO, ...]
    total_count: int
