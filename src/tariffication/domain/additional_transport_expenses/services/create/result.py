from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult, DomainResultDTO


@dataclass(frozen=True)
class AdditionalTransportExpenseDomainResultDTO(DomainResultDTO):
    id: int


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseDomainResult(DomainResult):
    data: AdditionalTransportExpenseDomainResultDTO
