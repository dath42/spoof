from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult, DomainResultDTO


@dataclass(frozen=True)
class AdditionalTransportExpenseParentDomainResultDTO(DomainResultDTO):
    id: int


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseParentDomainResult(DomainResult):
    data: AdditionalTransportExpenseParentDomainResultDTO
