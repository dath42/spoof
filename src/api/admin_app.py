from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from src.config import settings
from src.shared_kernel.adapters.admin.app import AdminApplication
from src.shared_kernel.adapters.db.connection import AsyncAlchemyConnection
from src.shared_kernel.adapters.fastapi.healthcheck import healthcheck


class AdminAPIApplication:
    fastapi_app: FastAPI

    def __init__(self):
        @asynccontextmanager
        async def lifespan(_app: FastAPI):
            await self.db.connect()
            self._create_admin_app()
            yield
            await self.db.disconnect()

        self.db = AsyncAlchemyConnection(
            dsn=settings.db.dsn,
            connect_attempts=settings.db.connect_max_attempts,
            wait_min_s=settings.db.retry_wait_min_s,
            wait_max_s=settings.db.retry_wait_max_s,
            wait_multiplier=settings.db.retry_multiplier,
            pool_size=settings.db.pool_size,
            max_overflow=settings.db.max_overflow,
            pool_recycle=settings.db.pool_recycle,
            pool_pre_ping=settings.db.pool_pre_ping,
            pool_timeout=settings.db.pool_timeout,
            echo=settings.db.echo,
        )
        self.fastapi_app = FastAPI(
            lifespan=lifespan,
            root_path=settings.admin_site.admin_root_path,
            openapi_url=None,
        )
        self._configure_routes()
        self._configure_middlewares()

    def _configure_routes(self) -> None:
        self.fastapi_app.add_route(
            path='/healthcheck',
            route=healthcheck,
            methods=['GET'],
            name='admin-healthcheck',
            include_in_schema=False,
        )

    def _configure_middlewares(self) -> None:
        self.fastapi_app.add_middleware(
            ProxyHeadersMiddleware,
            trusted_hosts=settings.admin_site.admin_trusted_hosts,
        )

    def _create_admin_app(self):
        admin_app = AdminApplication(
            app=self.fastapi_app,
            engine=self.db._engine,
            title=settings.admin_site.admin_title,
            base_url=settings.admin_site.admin_api_prefix,
        )
        admin_app.register_domain(domain='tariffication')
        admin_app.register_domain(domain='users')
