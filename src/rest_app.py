from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.main import FastAPIApplication
from src.app_pool import AppPool


class RESTApplication:
    """Скелет REST-слоя: связывает `AppPool` и FastAPI-приложение (как в t12 `RESTApplication`)."""

    def __init__(self, app_pool: AppPool) -> None:
        self.app_pool = app_pool

        @asynccontextmanager
        async def lifespan(_app: FastAPI):
            await self.app_pool.startup()
            yield
            await self.app_pool.shutdown()

        self.app = FastAPIApplication(lifespan=lifespan)
        self.fastapi_app = self.app.fastapi
        self._configure_dependencies()

    def _configure_dependencies(self) -> None:
        """Здесь: `self.app.fastapi.dependency_overrides.update({...})`"""
        self.app.fastapi.dependency_overrides.update({})
