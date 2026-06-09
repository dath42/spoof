from __future__ import annotations

from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from argon2 import PasswordHasher
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.config import settings
from src.users.adapters.db.models.users import Permission, Role, Session, User
from src.users.adapters.repositories.users_alchemy_repo import PasswordHasherArgon2Repo
from src.users.domain.enums import SessionStatusEnum
from src.users.domain.roles import RoleEnum


@pytest.fixture
def users_insert_permission(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[str], Awaitable[Permission]]:
    async def _insert(code: str) -> Permission:
        permission = Permission(code=code)
        db_session_in_active_transaction.add(permission)
        await db_session_in_active_transaction.flush()
        return permission

    return _insert


@pytest.fixture
def users_insert_role(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[str, list[Permission] | None], Awaitable[Role]]:
    async def _insert(name: str, permissions: list[Permission] | None = None) -> Role:
        role = Role(name=name)
        if permissions is not None:
            role.permissions = permissions
        db_session_in_active_transaction.add(role)
        await db_session_in_active_transaction.flush()
        return role

    return _insert


@pytest.fixture
def users_fetch_permissions(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[list[Permission]]]:
    async def _fetch() -> list[Permission]:
        result = await db_session_in_active_transaction.scalars(
            select(Permission).order_by(Permission.code),
        )
        return list(result.all())

    return _fetch


@pytest.fixture
def users_fetch_roles_with_permissions(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[dict[str, list[str]]]]:
    async def _fetch() -> dict[str, list[str]]:
        result = await db_session_in_active_transaction.scalars(
            select(Role).options(selectinload(Role.permissions)).order_by(Role.name),
        )
        return {role.name: sorted(permission.code for permission in role.permissions) for role in result.all()}

    return _fetch


@pytest.fixture
def users_count_permissions(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[int]]:
    async def _count() -> int:
        total = await db_session_in_active_transaction.scalar(
            select(func.count()).select_from(Permission),
        )
        return int(total or 0)

    return _count


@pytest.fixture
def users_count_roles(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[int]]:
    async def _count() -> int:
        total = await db_session_in_active_transaction.scalar(
            select(func.count()).select_from(Role),
        )
        return int(total or 0)

    return _count


@pytest.fixture
def users_insert_user(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[User]]:
    async def _insert(
        *,
        email: str,
        role_id: int,
        admin_password: str | None = None,
    ) -> User:
        password_hash = None
        if admin_password is not None:
            password_hasher_repo = PasswordHasherArgon2Repo(
                password_hasher=PasswordHasher(
                    time_cost=settings.users.hasher_time_cost,
                    memory_cost=settings.users.hasher_memory_cost,
                    parallelism=settings.users.hasher_parallelism,
                    hash_len=settings.users.hasher_hash_len,
                    salt_len=settings.users.hasher_salt_len,
                ),
            )
            password_hash = password_hasher_repo.hash(admin_password)
        user = User(email=email, role_id=role_id, password_hash=password_hash, is_active=True)
        db_session_in_active_transaction.add(user)
        await db_session_in_active_transaction.flush()
        return user

    return _insert


@pytest.fixture
def users_fetch_user_by_email(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[str], Awaitable[User | None]]:
    async def _fetch(email: str) -> User | None:
        return await db_session_in_active_transaction.scalar(
            select(User).where(User.email == email),
        )

    return _fetch


@pytest.fixture
def users_fetch_admin_role_id(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[int]]:
    async def _fetch() -> int:
        role_id = await db_session_in_active_transaction.scalar(
            select(Role.id).where(Role.name == RoleEnum.admin.value),
        )
        assert role_id is not None
        return role_id

    return _fetch


@pytest.fixture
def users_count_users(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[int]]:
    async def _count() -> int:
        total = await db_session_in_active_transaction.scalar(
            select(func.count()).select_from(User),
        )
        return int(total or 0)

    return _count


@pytest.fixture
def users_insert_session(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[Session]]:
    async def _insert(
        *,
        user_id: int,
        token: UUID | None = None,
        status: SessionStatusEnum = SessionStatusEnum.ACTIVE,
        expires_at: datetime | None = None,
        refresh_token: str = uuid4().hex,
    ) -> Session:
        session_row = Session(
            user_id=user_id,
            token=token or uuid4(),
            status=status,
            expires_at=expires_at or datetime.now(UTC) + timedelta(days=1),
            refresh_token=refresh_token,
        )
        db_session_in_active_transaction.add(session_row)
        await db_session_in_active_transaction.flush()
        return session_row

    return _insert


@pytest.fixture
def users_fetch_session(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[int]]:
    async def _fetch(session_id: int) -> Session:
        repo_session = await db_session_in_active_transaction.scalar(
            select(Session).where(Session.id == session_id),
        )
        return repo_session

    return _fetch


@pytest.fixture
def users_assign_user_permissions(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[int, list[str]], Awaitable[None]]:
    async def _assign(user_id: int, permission_codes: list[str]) -> None:
        user = await db_session_in_active_transaction.scalar(
            select(User).options(selectinload(User.permissions)).where(User.id == user_id),
        )
        assert user is not None
        permissions = list(
            await db_session_in_active_transaction.scalars(
                select(Permission).where(Permission.code.in_(permission_codes)),
            ),
        )
        user.permissions = permissions
        await db_session_in_active_transaction.flush()

    return _assign
