import uuid

import sqlalchemy as sa
from sqlalchemy.orm import load_only

from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.tariffication.adapters.db.models.users import ResponsiblePerson, TarifficationUser
from src.tariffication.domain.user.repo import UsersAbstractRepo
from src.tariffication.domain.user.repo_dto import CreateUserRepoInput, CreateUserRepoOutput


class UsersAlchemyRepo(UsersAbstractRepo, AlchemyBaseRepo):
    async def exists_responsible_person(self, email: str) -> bool:
        return await self.object_exists(ResponsiblePerson.email == email)

    async def create(self, dto: CreateUserRepoInput) -> CreateUserRepoOutput:
        stmt = (
            sa.select(ResponsiblePerson)
            .where(ResponsiblePerson.email == dto.email)
            .options(load_only(ResponsiblePerson.id, ResponsiblePerson.guid))
        )
        async with self.session_manager.use_transaction() as session:
            user = TarifficationUser(
                id=dto.id,
                email=dto.email,
            )
            session.add(user)
            await session.flush()
            responsible_person = (await session.execute(stmt)).scalar_one()
            await session.execute(
                sa.update(ResponsiblePerson),
                {'id': responsible_person.id, 'user_id': user.id},
            )
            return CreateUserRepoOutput(
                responsible_person_guid=responsible_person.guid,
                email=user.email,
                id=user.id,
            )

    async def exists(self, id_: int) -> bool:
        return await self.object_exists(TarifficationUser.id == id_)


class UsersInMemoryRepo(UsersAbstractRepo):
    def __init__(self):
        self.is_exists_responsible_person = True
        self.is_exists = False
        self.created_objects = []

    async def exists_responsible_person(self, email: str) -> bool:
        return self.is_exists_responsible_person

    async def create(self, dto: CreateUserRepoInput) -> CreateUserRepoOutput:
        created_obj = CreateUserRepoOutput(
            responsible_person_guid=uuid.uuid4(),
            email=dto.email,
            id=dto.id,
        )
        self.created_objects.append(created_obj)
        return created_obj

    async def exists(self, id_: int) -> bool:
        return self.is_exists
