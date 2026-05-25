from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.app import AbstractApplication
from src.shared_kernel.application.command import Command


@dataclass(frozen=True)
class SchedulerJob:
    """Задача планировщика"""

    identifier: str
    command: Command
    trigger: Any


class AbstractScheduler(ABC):
    """Абстрактный класс планировщика для запуска периодических задач"""

    def __init__(self, logger: AbstractLogger, application: AbstractApplication, jobs: list[SchedulerJob]):
        self._logger = logger
        self._app = application
        self._jobs = jobs

    @abstractmethod
    def start(self) -> None:
        """Запустить планировщик"""

    @abstractmethod
    def stop(self) -> None:
        """Остановить планировщик"""
