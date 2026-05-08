from __future__ import annotations

from abc import ABC, abstractmethod

from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.exceptions import EmptyOutboxException
from src.shared_kernel.application.outbox.abstract_outbox import AbstractOutbox
from src.shared_kernel.application.result import Result
from src.shared_kernel.domain.event import DomainEvent


class AbstractCommandAction(ABC):
    def __init__(self, uow: AbstractUnitOfWork | None, outbox: AbstractOutbox | None):
        self.uow = uow
        self.outbox = outbox

    @abstractmethod
    async def act(self, cmd: Command) -> Result | None: ...

    async def save_events(self, events: list[DomainEvent]):
        if not self.outbox:
            raise EmptyOutboxException('Для публикации событий нужно передать outbox.')
        await self.outbox.add(events=events)
