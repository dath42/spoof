from __future__ import annotations

from collections.abc import Awaitable, Callable

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.users.adapters.db.models.users import Permission, Role, User


@pytest.fixture
def users_insert_user(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[User]]:
    async def _insert(
        *,
        email: str,
        role_id: int,
        last_name: str | None = None,
        first_name: str | None = None,
        middle_name: str | None = None,
        full_name: str | None = None,
        phone: str | None = None,
        position: str | None = None,
        comment: str | None = None,
    ) -> User:
        user = User(
            email=email,
            last_name=last_name,
            first_name=first_name,
            middle_name=middle_name,
            full_name=full_name,
            phone=phone,
            position=position,
            comment=comment,
            role_id=role_id,
            password_hash=None,
        )
        db_session_in_active_transaction.add(user)
        await db_session_in_active_transaction.flush()
        return user

    return _insert


@pytest.fixture
def users_fetch_role_id(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[int]]:
    async def _fetch(*, role_name: str) -> int:
        role_id = await db_session_in_active_transaction.scalar(
            select(Role.id).where(Role.name == role_name),
        )
        assert role_id is not None
        return role_id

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
