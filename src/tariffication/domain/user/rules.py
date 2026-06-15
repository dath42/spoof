from src.shared_kernel.domain.abstract_rules import AbstractDomainServiceRule
from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.domain.user.repo import UsersAbstractRepo


class ResponsiblePersonExists(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'RESPONSIBLE_PERSON_EXISTS'

    def __init__(self, email: str, repo: UsersAbstractRepo):
        self.email = email
        self.repo = repo

    async def is_broken(self) -> bool:
        return not await self.repo.exists_responsible_person(self.email)

    @property
    def message(self) -> str:
        return f'Ответственное лицо с email={self.email} не существует.'


class UserNotExists(AbstractDomainServiceRule):
    exception_class = AlreadyExistsException
    exception_code = 'USER_NOT_EXISTS'

    def __init__(self, id_: int, repo: UsersAbstractRepo):
        self.id = id_
        self.repo = repo

    async def is_broken(self) -> bool:
        return await self.repo.exists(self.id)

    @property
    def message(self) -> str:
        return f'Пользователь с id={self.id} уже существует.'
