from __future__ import annotations

from collections.abc import Callable

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.tariffication.adapters.db.models.users import ResponsiblePerson, TarifficationUser
from src.tariffication.adapters.repositories.users_repo import UsersAlchemyRepo
from src.tariffication.domain.user.repo_dto import CreateUserRepoInput


class TestUsersAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self, users_repo: UsersAlchemyRepo):
        self.repo = users_repo

    @staticmethod
    async def fetch_user(
        db_session: AsyncSession,
        user_id: int,
    ) -> TarifficationUser | None:
        query_result = await db_session.execute(
            select(TarifficationUser).where(TarifficationUser.id == user_id),
        )
        return query_result.scalar_one_or_none()

    @staticmethod
    async def fetch_responsible_person_by_email(
        db_session: AsyncSession,
        email: str,
    ) -> ResponsiblePerson | None:
        query_result = await db_session.execute(
            select(ResponsiblePerson).where(ResponsiblePerson.email == email),
        )
        return query_result.scalar_one_or_none()

    @pytest.mark.asyncio
    async def test_exists__user_exists__returns_true(
        self,
        users_existing_user_id: int,
    ) -> None:
        # arrange
        user_id = users_existing_user_id

        # act
        exists_result = await self.repo.exists(id_=user_id)

        # assert
        assert exists_result is True

    @pytest.mark.asyncio
    async def test_exists__user_missing__returns_false(
        self,
        users_nonexistent_id: int,
    ) -> None:
        # arrange
        user_id = users_nonexistent_id

        # act
        exists_result = await self.repo.exists(id_=user_id)

        # assert
        assert exists_result is False

    @pytest.mark.asyncio
    async def test_exists_responsible_person__responsible_person_exists__returns_true(
        self,
        users_responsible_person_email: str,
    ) -> None:
        # arrange
        email = users_responsible_person_email

        # act
        exists_result = await self.repo.exists_responsible_person(email=email)

        # assert
        assert exists_result is True

    @pytest.mark.asyncio
    async def test_exists_responsible_person__responsible_person_missing__returns_false(
        self,
        users_nonexistent_id: int,
    ) -> None:
        # arrange
        email = f'pytest.users.missing.{users_nonexistent_id}@example.com'

        # act
        exists_result = await self.repo.exists_responsible_person(email=email)

        # assert
        assert exists_result is False

    @pytest.mark.asyncio
    async def test_create__valid_dto__creates_user_and_links_responsible_person(
        self,
        users_create_seed: None,
        users_create_repo_input_factory: Callable[..., CreateUserRepoInput],
        db_session_in_active_transaction: AsyncSession,
    ) -> None:
        # arrange
        create_dto = users_create_repo_input_factory()

        # act
        create_output = await self.repo.create(dto=create_dto)

        # assert
        user_row = await self.fetch_user(db_session_in_active_transaction, create_dto.id)
        assert user_row is not None
        assert user_row.id == create_dto.id
        assert user_row.email == create_dto.email

        responsible_person_row = await self.fetch_responsible_person_by_email(
            db_session_in_active_transaction,
            create_dto.email,
        )
        assert responsible_person_row is not None
        assert responsible_person_row.user_id == create_dto.id
        assert create_output.id == create_dto.id
        assert create_output.email == create_dto.email
        assert create_output.responsible_person_guid == responsible_person_row.guid
