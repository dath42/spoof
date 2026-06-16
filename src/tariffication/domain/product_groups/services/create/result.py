from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult, DomainResultDTO
from src.tariffication.domain.product_groups.services.create.domain_event import ProductGroupCreatedDomainEvent


@dataclass(frozen=True)
class CreateProductGroupResultDTO(DomainResultDTO):
    id: int


@dataclass(frozen=True)
class CreateProductGroupDomainResult(DomainResult):
    data: CreateProductGroupResultDTO
    events: list[ProductGroupCreatedDomainEvent]
