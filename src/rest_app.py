from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.fastapi_application import FastAPIApplication
from src.app_pool import AppPool


class RESTApplication:
    """Скелет REST-слоя: связывает `AppPool` и FastAPI-приложение (как в t12 `RESTApplication`)."""

    def __init__(
        self,
        app_pool: AppPool,
        title: str,
        version: str,
        description: str,
        openapi_version: str,
        allow_origins: list[str],
        allow_methods: list[str],
        allow_headers: list[str],
        allow_credentials: bool,
        expose_headers: list[str],
        api_root_path: str,
    ) -> None:
        self.app_pool = app_pool

        @asynccontextmanager
        async def lifespan(_app: FastAPI):
            await self.app_pool.startup()
            yield
            await self.app_pool.shutdown()

        self.app = FastAPIApplication(
            title=title,
            version=version,
            description=description,
            openapi_version=openapi_version,
            allow_origins=allow_origins,
            allow_methods=allow_methods,
            allow_headers=allow_headers,
            allow_credentials=allow_credentials,
            expose_headers=expose_headers,
            api_root_path=api_root_path,
            lifespan=lifespan,
        )
        self.fastapi_app = self.app.fastapi
        self._configure_dependencies()

    def _configure_dependencies(self) -> None:
        """Здесь: `self.app.fastapi.dependency_overrides.update({...})`"""
        self.app.fastapi.dependency_overrides.update({})
