from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class CounterpartyResultDTO:
    id: int
    name: str
    full_name: str
    inn: str
    kpp: str | None


@dataclass(frozen=True)
class GetCounterpartiesResult(Result):
    counterparties: tuple[CounterpartyResultDTO, ...]
    total_count: int
