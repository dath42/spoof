from __future__ import annotations

from src.api.main import FastAPIApplication
from src.app_pool import AppPool


class RESTApplication:
    """Скелет REST-слоя: связывает `AppPool` и FastAPI-приложение (как в t12 `RESTApplication`)."""

    def __init__(self, app_pool: AppPool) -> None:
        self.app_pool = app_pool
        self.app = FastAPIApplication()
        self.fastapi_app = self.app.fastapi
        self._configure_dependencies()

    def _configure_dependencies(self) -> None:
        """Здесь: `self.app.fastapi.dependency_overrides.update({...})` по образцу t12."""
        self.app.fastapi.dependency_overrides.update({})
