from src.shared_kernel.adapters.inbox.queue import QueueDefinition
from src.tariffication.adapters.inbox.schemas import CreateUserInboxEventPayloadSchema
from src.tariffication.application.user.actions.create_user.command import CreateUserCommand


class UserCreatedQueueDefinition(QueueDefinition):
    routing_keys = ('users.user_created',)
    domain = 'tariffication'
    cmd = CreateUserCommand
    payload_schema = CreateUserInboxEventPayloadSchema
