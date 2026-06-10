from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class AdditionalTransportExpenseResultDTO:
    id: int
    name: str
    code: str
    is_delivery_rate: bool | None


@dataclass(frozen=True)
class GetAdditionalTransportExpensesResult(Result):
    additional_transport_expenses: tuple[AdditionalTransportExpenseResultDTO, ...]
    total_count: int
