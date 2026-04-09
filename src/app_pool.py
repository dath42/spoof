from __future__ import annotations

from src.shared_kernel.application.abstract_app import AbstractApplication
from src.shared_kernel.application.abstract_logger import AbstractLogger


class AppPool:
    """Контейнер доменных application (скелет по образцу t12 `AppPool`, без publisher-ов)."""

    def __init__(self, logger: AbstractLogger) -> None:
        self.applications: dict[type[AbstractApplication], AbstractApplication] = {}
        self.logger = logger
        self._configure()

    def _configure(self) -> None:
        self._configure_applications()

    def _configure_applications(self) -> None:
        """Здесь: собрать доменные application в `self.applications`."""
