from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class NomenclatureParentResultDTO:
    id: int
    name: str
    children: list[NomenclatureParentResultDTO]


@dataclass(frozen=True)
class GetNomenclatureParentsResult(Result):
    parents: list[NomenclatureParentResultDTO]
