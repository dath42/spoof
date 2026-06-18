from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult, DomainResultDTO
from src.tariffication.domain.product_groups.services.create_parent.domain_event import (
    ProductGroupParentCreatedDomainEvent,
)


@dataclass(frozen=True)
class CreateProductGroupParentResultDTO(DomainResultDTO):
    id: int


@dataclass(frozen=True)
class CreateProductGroupParentDomainResult(DomainResult):
    data: CreateProductGroupParentResultDTO
    events: list[ProductGroupParentCreatedDomainEvent]
