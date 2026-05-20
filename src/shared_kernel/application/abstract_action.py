from __future__ import annotations

from abc import ABC, abstractmethod

from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_rule import AbstractApplicationRule
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.config import Config
from src.shared_kernel.application.outbox.abstract_outbox import AbstractOutbox
from src.shared_kernel.application.query import Query
from src.shared_kernel.application.result import Result
from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.event import DomainEvent
from src.shared_kernel.domain.mixins import AsyncCheckRulesMixin
from src.shared_kernel.domain.services import AbstractDomainService


class Action(AsyncCheckRulesMixin[AbstractApplicationRule]):
    """Базовый класс action"""

    def __init__(
        self,
        uow: AbstractUnitOfWork,
        logger: AbstractLogger,
        config: Config | None = None,
    ):
        self.logger = logger
        self.config = config
        self.uow = uow


class AbstractCommandAction[DomainServiceType: AbstractDomainService, ConfigType: Config | None](Action, ABC):
    """Абстрактный класс командного экшена. Принимает команду для выполнения операций изменения в системе."""

    def __init__(
        self,
        uow: AbstractUnitOfWork,
        logger: AbstractLogger,
        outbox: AbstractOutbox,
        domain_service: DomainServiceType,
        config: ConfigType = None,
    ):
        self.outbox = outbox
        self.domain_service = domain_service
        super().__init__(uow=uow, logger=logger, config=config)

    async def save_events(self, events: list[DomainEvent]):
        await self.outbox.add(events=events)

    async def act(self, *, cmd: Command) -> Result | None:
        return await self.execute_command(cmd=cmd)

    @abstractmethod
    async def execute_command(self, cmd: Command) -> Result | None: ...


class AbstractQueryAction[RepoType: AbstractRepo, ConfigType: Config | None](Action, ABC):
    """Абстрактный класс экшена для чтения. Принимает query для выполнения операций чтения."""

    def __init__(
        self,
        uow: AbstractUnitOfWork,
        logger: AbstractLogger,
        repo: RepoType,
        config: ConfigType = None,
    ):
        self.repo = repo
        super().__init__(uow=uow, logger=logger, config=config)

    async def read(self, *, query: Query) -> Result:
        return await self.execute_query(query=query)

    @abstractmethod
    async def execute_query(self, query: Query) -> Result: ...
