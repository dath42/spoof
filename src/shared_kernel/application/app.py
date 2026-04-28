from abc import ABC, abstractmethod

from src.shared_kernel.application.abstract_action import AbstractCommandAction, AbstractQueryAction
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.exceptions import InvalidCommandException, InvalidQueryException
from src.shared_kernel.application.query import Query
from src.shared_kernel.application.result import Result


class AbstractApplication(ABC):
    """Абстракция приложения"""

    def __init__(
        self,
        logger: AbstractLogger,
    ) -> None:
        self.MAP_COMMAND_ACTIONS: dict[type[Command], AbstractCommandAction] = {}
        self.MAP_QUERY_ACTIONS: dict[type[Query], AbstractQueryAction] = {}
        self.logger = logger

    def register_command_action(self, cmd_type: type[Command], action: AbstractCommandAction):
        self.MAP_COMMAND_ACTIONS[cmd_type] = action

    def register_query_action(self, query_type: type[Query], action: AbstractQueryAction):
        self.MAP_QUERY_ACTIONS[query_type] = action

    async def call_command_action(self, *, cmd: Command) -> Result | None:
        action = self.MAP_COMMAND_ACTIONS.get(type(cmd), None)
        if not action:
            raise InvalidCommandException(
                message=f'Нет обработчика команды {cmd.__class__.__name__}',
                code='INVALID_COMMAND',
                details={'application': f'{self.__class__.__name__}'},
            )
        return await action.act(cmd=cmd)

    async def call_query_action(self, *, query: Query) -> Result:
        action = self.MAP_QUERY_ACTIONS.get(type(query), None)
        if not action:
            raise InvalidQueryException(
                message=f'Нет обработчика query {query.__class__.__name__}',
                code='INVALID_QUERY',
                details={'application': f'{self.__class__.__name__}'},
            )
        return await action.read(query=query)

    @abstractmethod
    def register_actions(self):
        """Метод для регистрации экшенов приложения"""
