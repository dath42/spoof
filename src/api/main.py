from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import BaseRoute
from starlette.types import Lifespan

from src.api.exception_handlers import unknown_exception_handler
from src.api.web import router as web_router
from src.config import settings


class FastAPIApplication:
    TITLE = settings.api.name
    VERSION = settings.api.version
    DESCRIPTION = settings.api.description
    OPENAPI_VERSION = settings.api.openapi_version

    def __init__(self, lifespan: Lifespan[FastAPI] | None = None):
        self.fastapi = FastAPI(
            lifespan=lifespan,
            docs_url='/v1/docs',
            redoc_url='/v1/redoc',
            openapi_url='/v1/openapi.json',
        )
        self.fastapi.openapi = self._configure_openapi
        self._configure_middlewares()
        self._configure_routes()
        self._configure_exception_handlers()

    def _configure_routes(self):
        self.fastapi.root_path = settings.api.root_path

        self.fastapi.include_router(web_router.router, prefix='/web')

    def _configure_middlewares(self):
        self.fastapi.add_middleware(
            CORSMiddleware,
            allow_origins=settings.api.allow_origins,
            allow_credentials=settings.api.allow_credentials,
            allow_methods=settings.api.allow_methods,
            allow_headers=settings.api.allow_headers,
            expose_headers=settings.api.expose_headers,
        )

    def _configure_exception_handlers(self):
        self.fastapi.exception_handler(Exception)(unknown_exception_handler)

    def _configure_openapi(self) -> dict[str, Any]:
        if self.fastapi.openapi_schema:
            return self.fastapi.openapi_schema

        self._openapi_schema = self._get_openapi_schema_for_routes(routes=self.fastapi.routes)
        # TODO: Добавить лого
        self.fastapi.openapi_schema = self._openapi_schema
        return self.fastapi.openapi_schema

    def _get_openapi_schema_for_routes(self, routes: Sequence[BaseRoute]) -> dict[str, Any]:
        return get_openapi(
            title=self.TITLE,
            version=self.VERSION,
            description=self.DESCRIPTION,
            routes=routes,
            openapi_version=self.OPENAPI_VERSION,
        )
