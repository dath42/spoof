from abc import ABC, abstractmethod

from src.shared_kernel.domain.aggregate import AggregateRoot
from src.shared_kernel.domain.argument import CreateArgument, ToDomainArgument


class AbstractAggregateFactory(ABC):
    @classmethod
    @abstractmethod
    def create(cls, argument: CreateArgument) -> AggregateRoot:
        pass

    @classmethod
    @abstractmethod
    def to_domain(cls, argument: ToDomainArgument) -> AggregateRoot:
        pass
