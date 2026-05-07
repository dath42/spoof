from abc import abstractmethod

from src.shared_kernel.application.outbox.dto import GetOutboxEventsRepoOutput, UpdateOutboxEventRepoInput
from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.event import DomainEvent


class AbstractOutbox(AbstractRepo):
    @abstractmethod
    async def add(self, events: list[DomainEvent]):
        """Сохраняет доменные события"""

    @abstractmethod
    async def update(self, events: list[UpdateOutboxEventRepoInput]):
        """Обновляет события по переданной информации"""

    @abstractmethod
    async def get(self, limit: int) -> GetOutboxEventsRepoOutput:
        """Возвращает список событий с общим количеством, которые предварительно были переведены в статус PUBLISHING"""
