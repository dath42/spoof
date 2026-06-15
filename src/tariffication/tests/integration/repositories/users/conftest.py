from __future__ import annotations

import datetime as dt
import uuid
from collections.abc import Awaitable, Callable

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.db.models.reference_books import OKS, Division
from src.tariffication.adapters.db.models.users import ResponsiblePerson, TarifficationUser
from src.tariffication.adapters.repositories.users_repo import UsersAlchemyRepo
from src.tariffication.domain.user.repo_dto import CreateUserRepoInput


USERS_TEST_NONEXISTENT_ID = 9_999_999_999
USERS_TEST_CREATE_USER_ID = 42
USERS_TEST_EMAIL = 'pytest.users.create@example.com'
USERS_TEST_EXISTING_USER_EMAIL = 'pytest.users.existing@example.com'
USERS_TEST_RESPONSIBLE_PERSON_EMAIL = 'pytest.users.responsible_person@example.com'
USERS_TEST_MISSING_RESPONSIBLE_PERSON_EMAIL = 'pytest.users.missing_responsible_person@example.com'


@pytest.fixture
def users_nonexistent_id() -> int:
    return USERS_TEST_NONEXISTENT_ID


@pytest.fixture
def users_repo(
    db_session_in_active_transaction: AsyncSession,
) -> UsersAlchemyRepo:
    return UsersAlchemyRepo(session_manager=AsyncAlchemySessionManager())


@pytest.fixture
def users_tariffication_user_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        email: str,
        user_id: int | None = None,
    ) -> int:
        row = TarifficationUser(email=email)
        if user_id is not None:
            row.id = user_id
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
async def users_existing_user_id(
    users_tariffication_user_insert: Callable[..., Awaitable[int]],
) -> int:
    return await users_tariffication_user_insert(email=USERS_TEST_EXISTING_USER_EMAIL)


@pytest.fixture
def users_oks_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(*, name: str) -> int:
        row = OKS(
            name=name,
            start_time_daily_shipment=dt.time(8, 0, tzinfo=dt.UTC),
            end_time_daily_shipment=dt.time(20, 0, tzinfo=dt.UTC),
            is_night_shipment_allowed=False,
            is_time_in_hours=True,
            is_archived=False,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def users_division_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(*, name: str, oks_id: int | None = None) -> int:
        row = Division(
            name=name,
            production_division_id=None,
            oks_id=oks_id,
            region_id=None,
            railway_station_id=None,
            is_archived=False,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def users_responsible_person_insert(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        full_name: str,
        email: str,
        oks_id: int,
        division_id: int,
        user_id: int | None = None,
    ) -> int:
        row = ResponsiblePerson(
            full_name=full_name,
            email=email,
            oks_id=oks_id,
            division_id=division_id,
            user_id=user_id,
            is_archived=False,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
async def users_responsible_person_email(
    users_oks_insert: Callable[..., Awaitable[int]],
    users_division_insert: Callable[..., Awaitable[int]],
    users_responsible_person_insert: Callable[..., Awaitable[int]],
) -> str:
    oks_id = await users_oks_insert(name='pytest.users.oks')
    division_id = await users_division_insert(
        name='pytest.users.division',
        oks_id=oks_id,
    )
    await users_responsible_person_insert(
        full_name='pytest.users.responsible_person',
        email=USERS_TEST_RESPONSIBLE_PERSON_EMAIL,
        oks_id=oks_id,
        division_id=division_id,
        user_id=None,
    )
    return USERS_TEST_RESPONSIBLE_PERSON_EMAIL


@pytest.fixture
async def users_create_seed(
    users_oks_insert: Callable[..., Awaitable[int]],
    users_division_insert: Callable[..., Awaitable[int]],
    users_responsible_person_insert: Callable[..., Awaitable[int]],
) -> None:
    oks_id = await users_oks_insert(name='pytest.users.create.oks')
    division_id = await users_division_insert(
        name='pytest.users.create.division',
        oks_id=oks_id,
    )
    await users_responsible_person_insert(
        full_name='pytest.users.create.responsible_person',
        email=USERS_TEST_EMAIL,
        oks_id=oks_id,
        division_id=division_id,
        user_id=None,
    )


@pytest.fixture
def users_create_repo_input_factory() -> Callable[..., CreateUserRepoInput]:
    def _factory(
        *,
        user_id: int = USERS_TEST_CREATE_USER_ID,
        email: str = USERS_TEST_EMAIL,
    ) -> CreateUserRepoInput:
        return CreateUserRepoInput(id=user_id, email=email)

    return _factory
