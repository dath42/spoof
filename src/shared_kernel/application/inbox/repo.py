from abc import abstractmethod
from uuid import UUID

from src.shared_kernel.application.enums import InboxEventStatusesEnum
from src.shared_kernel.application.inbox.dto import (
    CreateInboxEventRepoInput,
    GetInboxEventsRepoOutput,
    GetProcessingInboxEventsRepoOutput,
    UpdateInboxEventRepoInput,
)
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class InboxAbstractRepo(AbstractRepo):
    status_for_retrieval: InboxEventStatusesEnum

    @abstractmethod
    async def add(self, dto: CreateInboxEventRepoInput) -> None:
        """Запись события Inbox в базу"""

    @abstractmethod
    async def get(self, actions: list[str], limit: int) -> GetInboxEventsRepoOutput:
        """Получение списка событий Inbox для обработки"""

    @abstractmethod
    async def update(self, events: list[UpdateInboxEventRepoInput]):
        """Обновление списка событий Inbox"""

    @abstractmethod
    async def exists(self, event_id: UUID, action: str) -> bool:
        """Проверка на существование сообщения для action"""

    @abstractmethod
    async def get_stuck_in_processing(self, duration: int) -> list[GetProcessingInboxEventsRepoOutput]:
        """Получение списка событий Inbox в статусе Processing по duration (в минутах) нахождения в статусе"""
