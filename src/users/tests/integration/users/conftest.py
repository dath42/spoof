from __future__ import annotations

from collections.abc import Awaitable, Callable

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.users.adapters.db.models.users import Permission, Role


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
