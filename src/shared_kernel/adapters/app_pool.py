from abc import ABC, abstractmethod

from src.shared_kernel.application.app import AbstractApplication


class AbstractAppPool(ABC):
    @abstractmethod
    def __getitem__(self, key: type[AbstractApplication]) -> AbstractApplication: ...

    @abstractmethod
    async def startup(self): ...

    @abstractmethod
    async def shutdown(self): ...
