from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.shared_kernel.domain.exceptions import DomainException


class AbstractDomainRule[ObjectType](ABC):
    """Абстрактный класс, описывающий правило агрегата."""

    def __init__(self, *, obj: ObjectType):
        self.obj: ObjectType = obj

    @property
    @abstractmethod
    def exception_class(self) -> type[DomainException]:
        pass

    @property
    @abstractmethod
    def exception_code(self) -> str:
        pass

    @abstractmethod
    def is_broken(self) -> bool:
        pass

    @property
    @abstractmethod
    def message(self) -> str:
        pass


class AbstractAsyncRule(ABC):
    """Абстрактный класс, описывающий правила доменного сервиса"""

    @property
    @abstractmethod
    def exception_class(self) -> type[DomainException]: ...

    @property
    @abstractmethod
    def exception_code(self) -> str: ...

    @abstractmethod
    async def is_broken(self) -> bool: ...

    @property
    @abstractmethod
    def message(self) -> str: ...

    @property
    def details(self) -> dict[str, Any]:
        return {}


class AbstractDomainServiceRule(AbstractAsyncRule, ABC):
    pass
