from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class OksResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetOksResult(Result):
    oks: tuple[OksResultDTO, ...]
    total_count: int
