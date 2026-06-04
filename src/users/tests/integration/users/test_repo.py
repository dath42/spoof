from __future__ import annotations

from collections.abc import Awaitable, Callable

import pytest
from argon2 import PasswordHasher

from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.users.adapters.db.models.users import Permission, User
from src.users.adapters.repositories.users_alchemy_repo import PasswordHasherArgon2Repo, UsersAlchemyRepo
from src.users.domain.permissions import PermissionDomainEnum
from src.users.domain.roles import user_roles


class TestUsersAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = UsersAlchemyRepo(session_manager=AsyncAlchemySessionManager())
        self.password_hash_repo = PasswordHasherArgon2Repo(
            password_hasher=PasswordHasher(
                time_cost=settings.users.hasher_time_cost,
                memory_cost=settings.users.hasher_memory_cost,
                parallelism=settings.users.hasher_parallelism,
                hash_len=settings.users.hasher_hash_len,
                salt_len=settings.users.hasher_salt_len,
            ),
        )

    @staticmethod
    def expected_permission_codes() -> list[str]:
        return PermissionDomainEnum.all_paths()

    @staticmethod
    def expected_role_permissions() -> dict[str, list[str]]:
        return {
            role_name: sorted(str(code) for code in permission_codes)
            for role_name, permission_codes in user_roles.items()
        }

    @pytest.mark.asyncio
    async def test_update_permissions__empty_db__inserts_all_permissions_and_roles_with_expected_links(
        self,
        users_fetch_permissions: Callable[[], Awaitable[list[Permission]]],
        users_fetch_roles_with_permissions: Callable[[], Awaitable[dict[str, list[str]]]],
    ) -> None:
        # act
        await self.repo.update_permissions()

        # assert
        permissions = await users_fetch_permissions()
        roles = await users_fetch_roles_with_permissions()

        assert [permission.code for permission in permissions] == self.expected_permission_codes()
        assert roles == self.expected_role_permissions()

    @pytest.mark.asyncio
    async def test_update_permissions__called_twice__is_idempotent(
        self,
        users_count_permissions: Callable[[], Awaitable[int]],
        users_count_roles: Callable[[], Awaitable[int]],
        users_fetch_permissions: Callable[[], Awaitable[list[Permission]]],
        users_fetch_roles_with_permissions: Callable[[], Awaitable[dict[str, list[str]]]],
    ) -> None:
        # act
        await self.repo.update_permissions()
        permissions_count_after_first = await users_count_permissions()
        roles_count_after_first = await users_count_roles()

        await self.repo.update_permissions()

        # assert
        assert await users_count_permissions() == permissions_count_after_first
        assert await users_count_roles() == roles_count_after_first
        assert [permission.code for permission in await users_fetch_permissions()] == (self.expected_permission_codes())
        assert await users_fetch_roles_with_permissions() == self.expected_role_permissions()

    @pytest.mark.asyncio
    async def test_update_permissions__partial_permissions_exist__inserts_only_missing_and_syncs_roles(
        self,
        users_insert_permission: Callable[[str], Awaitable[Permission]],
        users_count_permissions: Callable[[], Awaitable[int]],
        users_fetch_permissions: Callable[[], Awaitable[list[Permission]]],
        users_fetch_roles_with_permissions: Callable[[], Awaitable[dict[str, list[str]]]],
    ) -> None:
        # arrange
        existing_codes = self.expected_permission_codes()[:3]
        for code in existing_codes:
            await users_insert_permission(code)
        count_before = await users_count_permissions()

        # act
        await self.repo.update_permissions()

        # assert
        assert count_before == len(existing_codes)
        assert await users_count_permissions() == len(self.expected_permission_codes())
        assert [permission.code for permission in await users_fetch_permissions()] == (self.expected_permission_codes())
        assert await users_fetch_roles_with_permissions() == self.expected_role_permissions()

    @pytest.mark.asyncio
    async def test_update_permissions__existing_role_with_wrong_permissions__replaces_role_permissions(
        self,
        users_insert_permission: Callable[[str], Awaitable[Permission]],
        users_insert_role: Callable[[str, list[Permission] | None], Awaitable[None]],
        users_fetch_roles_with_permissions: Callable[[], Awaitable[dict[str, list[str]]]],
    ) -> None:
        # arrange
        stale_permission = await users_insert_permission('admin.users.ro')
        await users_insert_role('admin', [stale_permission])

        # act
        await self.repo.update_permissions()

        # assert
        roles = await users_fetch_roles_with_permissions()
        assert roles['admin'] == self.expected_role_permissions()['admin']
        assert 'admin.users.ro' not in roles['admin']

    @pytest.mark.asyncio
    async def test_create_superuser__new_user__inserts_row_with_admin_role_and_settings(
        self,
        users_fetch_user_by_email: Callable[[str], Awaitable[User | None]],
        users_fetch_admin_role_id: Callable[[], Awaitable[int]],
        users_count_users: Callable[[], Awaitable[int]],
    ) -> None:
        # arrange
        email = settings.admin_site.admin_default_email
        password = settings.admin_site.admin_default_pass
        await self.repo.update_permissions()
        admin_role_id = await users_fetch_admin_role_id()

        # act
        password_hash = self.password_hash_repo.hash(value=password)
        user_id = await self.repo.create_superuser(email=email, password_hash=password_hash)

        # assert
        user = await users_fetch_user_by_email(email)
        is_password_valid = self.password_hash_repo.is_valid(
            value=password,
            hash_string=user.password_hash,
        )
        assert user is not None
        assert user_id == user.id
        assert user.email == email
        assert user.role_id == admin_role_id
        assert is_password_valid
        assert await users_count_users() == 1

    @pytest.mark.asyncio
    async def test_create_superuser__user_already_exists__returns_same_id_without_new_row(
        self,
        users_insert_user: Callable[..., Awaitable[User]],
        users_fetch_admin_role_id: Callable[[], Awaitable[int]],
        users_count_users: Callable[[], Awaitable[int]],
    ) -> None:
        # arrange
        email = settings.admin_site.admin_default_email
        password = settings.admin_site.admin_default_pass
        await self.repo.update_permissions()
        admin_role_id = await users_fetch_admin_role_id()
        existing = await users_insert_user(
            email=email,
            role_id=admin_role_id,
            admin_password='old-password',
        )
        assert await users_count_users() == 1

        # act
        password_hash = self.password_hash_repo.hash(value=password)
        user_id = await self.repo.create_superuser(email=email, password_hash=password_hash)

        # assert
        assert user_id == existing.id
        assert await users_count_users() == 1

    @pytest.mark.asyncio
    async def test_create_superuser__called_twice__is_idempotent(
        self,
        users_count_users: Callable[[], Awaitable[int]],
    ) -> None:
        # arrange
        email = settings.admin_site.admin_default_email
        password = settings.admin_site.admin_default_pass
        await self.repo.update_permissions()

        # act
        password_hash = self.password_hash_repo.hash(value=password)
        first_id = await self.repo.create_superuser(email=email, password_hash=password_hash)
        second_id = await self.repo.create_superuser(email=email, password_hash=password_hash)

        # assert
        assert first_id == second_id
        assert await users_count_users() == 1
