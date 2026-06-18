from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult, DomainResultDTO
from src.tariffication.domain.product_groups.services.update_parent.domain_event import (
    ProductGroupParentUpdatedDomainEvent,
)


@dataclass(frozen=True)
class UpdateProductGroupParentResultDTO(DomainResultDTO):
    id: int


@dataclass(frozen=True)
class UpdateProductGroupParentDomainResult(DomainResult):
    data: UpdateProductGroupParentResultDTO
    events: list[ProductGroupParentUpdatedDomainEvent]
