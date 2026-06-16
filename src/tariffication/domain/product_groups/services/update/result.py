from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult, DomainResultDTO
from src.tariffication.domain.product_groups.services.update.domain_event import ProductGroupUpdatedDomainEvent


@dataclass(frozen=True)
class UpdateProductGroupResultDTO(DomainResultDTO):
    id: int


@dataclass(frozen=True)
class UpdateProductGroupDomainResult(DomainResult):
    data: UpdateProductGroupResultDTO
    events: list[ProductGroupUpdatedDomainEvent]
