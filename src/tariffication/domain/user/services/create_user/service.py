from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.user.repo import UsersAbstractRepo
from src.tariffication.domain.user.repo_dto import CreateUserRepoInput
from src.tariffication.domain.user.rules import ResponsiblePersonExists, UserNotExists
from src.tariffication.domain.user.services.create_user.argument import CreateUserArgument
from src.tariffication.domain.user.services.create_user.domain_event import UserCreatedDomainEvent
from src.tariffication.domain.user.services.create_user.result import CreateUserDomainResult


class CreateUserDomainService(AbstractDomainService[UsersAbstractRepo]):
    async def execute(self, argument: CreateUserArgument) -> CreateUserDomainResult:
        await self.check_rules(
            rules=[
                UserNotExists(id_=argument.id, repo=self.repo),
                ResponsiblePersonExists(email=argument.email, repo=self.repo),
            ],
        )
        result = await self.repo.create(dto=CreateUserRepoInput(email=argument.email, id=argument.id))
        return CreateUserDomainResult(
            data=None,
            message=f'Создан пользователь id={result.id}',
            events=[UserCreatedDomainEvent(email=result.email, responsible_person_guid=result.responsible_person_guid)],
        )
