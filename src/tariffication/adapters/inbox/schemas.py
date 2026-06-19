from src.shared_kernel.adapters.inbox.schemas import AbstractInboxEventPayloadSchema
from src.tariffication.application.user.actions.create_user.command import CreateUserCommand


class CreateUserInboxEventPayloadSchema(AbstractInboxEventPayloadSchema):
    email: str
    user_id: int

    def to_command(self) -> CreateUserCommand:
        return CreateUserCommand(email=self.email, id=self.user_id)
