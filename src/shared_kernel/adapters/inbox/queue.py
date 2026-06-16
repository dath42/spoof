from dataclasses import dataclass

from pydantic.alias_generators import to_snake

from src.shared_kernel.adapters.inbox.schemas import AbstractInboxEventPayloadSchema
from src.shared_kernel.application.command import Command


@dataclass(frozen=True)
class QueueDefinition:
    routing_keys: tuple[str, ...]
    domain: str
    cmd: type[Command]
    payload_schema: type[AbstractInboxEventPayloadSchema]

    @classmethod
    def get_name(cls) -> str:
        action = to_snake(cls.cmd.__name__.replace('Command', ''))
        return f'{cls.domain}.{action}'
