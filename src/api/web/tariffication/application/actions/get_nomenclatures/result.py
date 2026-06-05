from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class NomenclatureResultDTO:
    id: int
    name: str
    code: str


@dataclass(frozen=True)
class GetNomenclaturesResult(Result):
    nomenclatures: list[NomenclatureResultDTO]
    total_count: int
