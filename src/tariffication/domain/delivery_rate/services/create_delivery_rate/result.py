from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult, DomainResultDTO


@dataclass(frozen=True)
class DeliveryRateDomainResultDTO(DomainResultDTO):
    id: int


@dataclass(frozen=True)
class CreateDeliveryRateDomainResult(DomainResult):
    data: DeliveryRateDomainResultDTO
