from __future__ import annotations

from collections.abc import Sequence
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from starlette.exceptions import HTTPException
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import BaseRoute

from src.api.web import router as web_router
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.shared_kernel.adapters.fastapi.exceptions.handlers import (
    already_exists_exception_handler,
    application_exception_handler,
    domain_exception_handler,
    http_exception_handler,
    invalid_data_exception_handler,
    not_found_exception_handler,
    permission_denied_exception_handler,
    request_validation_error_handler,
    unauthorized_exception_handler,
    unknown_exception_handler,
)
from src.shared_kernel.adapters.fastapi.exceptions.handlers.base import internal_exception_handler
from src.shared_kernel.adapters.fastapi.healthcheck import healthcheck
from src.shared_kernel.adapters.fastapi.middlewares import CorrelationIDMiddleware, TraceIDMiddleware
from src.shared_kernel.application.exceptions import (
    ApplicationException,
    PermissionDeniedException,
    UnauthorizedException,
)
from src.shared_kernel.domain.exceptions import (
    AlreadyExistsException,
    DomainException,
    InternalException,
    InvalidDataException,
    NotFoundException,
)


class FastAPIApplication:
    fastapi_app: FastAPI

    def __init__(
        self,
        app_pool: AbstractAppPool,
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
    ):
        @asynccontextmanager
        async def lifespan(_app: FastAPI):
            await app_pool.startup()
            yield
            await app_pool.shutdown()

        self.fastapi_app = FastAPI(
            lifespan=lifespan,
            docs_url='/v1/docs',
            redoc_url='/v1/redoc',
            openapi_url='/v1/openapi.json',
        )
        self.fastapi_app.root_path = api_root_path
        self.fastapi_app.openapi = self._configure_openapi

        self._allow_origins = allow_origins
        self._allow_methods = allow_methods
        self._allow_headers = allow_headers
        self._allow_credentials = allow_credentials
        self._expose_headers = expose_headers
        self._title = title
        self._version = version
        self._description = description
        self._openapi_version = openapi_version

        self._configure_middlewares()
        self._configure_routes()
        self._configure_exception_handlers()
        self._configure_dependencies(app_pool=app_pool)

    def _configure_routes(self):
        self.fastapi_app.include_router(web_router.web_router_v1, prefix='/web')
        self.fastapi_app.add_route(
            path='/healthcheck',
            route=healthcheck,
            methods=['GET'],
            name='api-healthcheck',
            include_in_schema=False,
        )

    def _configure_middlewares(self):
        self.fastapi_app.add_middleware(
            CORSMiddleware,
            allow_origins=self._allow_origins,
            allow_credentials=self._allow_credentials,
            allow_methods=self._allow_methods,
            allow_headers=self._allow_headers,
            expose_headers=self._expose_headers,
        )
        self.fastapi_app.add_middleware(TraceIDMiddleware)
        self.fastapi_app.add_middleware(CorrelationIDMiddleware)

    def _configure_exception_handlers(self):
        self.fastapi_app.exception_handler(PermissionDeniedException)(permission_denied_exception_handler)
        self.fastapi_app.exception_handler(UnauthorizedException)(unauthorized_exception_handler)
        self.fastapi_app.exception_handler(AlreadyExistsException)(already_exists_exception_handler)
        self.fastapi_app.exception_handler(NotFoundException)(not_found_exception_handler)
        self.fastapi_app.exception_handler(ApplicationException)(application_exception_handler)
        self.fastapi_app.exception_handler(InvalidDataException)(invalid_data_exception_handler)
        self.fastapi_app.exception_handler(DomainException)(domain_exception_handler)
        self.fastapi_app.exception_handler(HTTPException)(http_exception_handler)
        self.fastapi_app.exception_handler(RequestValidationError)(request_validation_error_handler)
        self.fastapi_app.exception_handler(InternalException)(internal_exception_handler)
        self.fastapi_app.exception_handler(Exception)(unknown_exception_handler)

    def _configure_openapi(self) -> dict[str, Any] | None:
        if self.fastapi_app.openapi_schema:
            return self.fastapi_app.openapi_schema

        self._openapi_schema = self._get_openapi_schema_for_routes(routes=self.fastapi_app.routes)
        # TODO: Добавить лого
        self.fastapi_app.openapi_schema = self._openapi_schema
        return self.fastapi_app.openapi_schema

    def _get_openapi_schema_for_routes(self, routes: Sequence[BaseRoute]) -> dict[str, Any]:
        return get_openapi(
            title=self._title,
            version=self._version,
            description=self._description,
            routes=routes,
            openapi_version=self._openapi_version,
        )

    def _configure_dependencies(self, app_pool: AbstractAppPool):
        self.fastapi_app.dependency_overrides.update({AbstractAppPool: lambda: app_pool})
