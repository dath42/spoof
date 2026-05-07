from abc import abstractmethod

from src.shared_kernel.application.inbox.dto import (
    CreateInboxEventRepoInput,
    InboxEventRepoOutput,
    UpdateInboxEventRepoInput,
)
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class AbstractInbox(AbstractRepo):
    @abstractmethod
    async def add(self, event: CreateInboxEventRepoInput) -> int:
        """Сохранение Inbox события"""

    @abstractmethod
    async def update(self, events: list[UpdateInboxEventRepoInput]):
        """Обновление Inbox событий"""

    @abstractmethod
    async def get(self, limit: int) -> list[InboxEventRepoOutput]:
        """Получение списка Inbox событий, которые предварительно были переведены в статус PROCESSING"""
