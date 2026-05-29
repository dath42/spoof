from typing import Protocol

from src.shared_kernel.application.app import AbstractApplication


class AppPool(Protocol):
    """Протокол для типизации DI FastAPI"""

    def __getitem__(self, key: type[AbstractApplication]) -> AbstractApplication: ...

    async def startup(self): ...

    async def shutdown(self): ...


async def get_app_pool() -> AppPool:
    raise RuntimeError('AppPool dependency is not configured')
