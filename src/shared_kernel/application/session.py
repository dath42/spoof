from __future__ import annotations

from contextlib import AbstractAsyncContextManager
from typing import Any, Protocol


class Session(Protocol):
    def begin(self, *args, **kwargs) -> AbstractAsyncContextManager[Any]: ...

    async def __aenter__(self) -> Session: ...

    async def __aexit__(self): ...

    async def close(self): ...
