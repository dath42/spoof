from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class AdditionalTransportExpensesParentResultDTO:
    id: int
    name: str
    children: tuple[AdditionalTransportExpensesParentResultDTO, ...]


@dataclass(frozen=True)
class GetAdditionalTransportExpensesParentsResult(Result):
    parents: tuple[AdditionalTransportExpensesParentResultDTO, ...]
