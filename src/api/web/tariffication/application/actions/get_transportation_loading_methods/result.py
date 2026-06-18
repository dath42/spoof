from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class TransportationLoadingMethodResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetTransportationLoadingMethodsResult(Result):
    transportation_loading_methods: tuple[TransportationLoadingMethodResultDTO, ...]
    total_count: int
