from abc import ABC, abstractmethod

from src.shared_kernel.application.exceptions import ApplicationException
from src.shared_kernel.domain.abstract_rules import AbstractAsyncRule


class AbstractApplicationRule(AbstractAsyncRule, ABC):
    """Абстрактный класс, описывающий правила application слоя"""

    @property
    @abstractmethod
    def exception_class(self) -> type[ApplicationException]: ...
