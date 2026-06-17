from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult


@dataclass(frozen=True)
class UpdateAdditionalTransportExpenseDomainResult(DomainResult):
    pass
