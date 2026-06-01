from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.users.adapters.db.models.users import Permission, Role, User
from src.users.domain.permissions import PermissionDomainEnum
from src.users.domain.repo import PasswordHasherAbstractRepo, UsersAbstractRepo
from src.users.domain.roles import RoleEnum, user_roles


class Argon2PasswordHasherRepo(PasswordHasherAbstractRepo):
    def __init__(self, password_hasher: PasswordHasher):
        self.password_hasher = password_hasher

    def is_valid(self, value: str, hash_string: str) -> bool:
        try:
            self.password_hasher.verify(hash_string, value)
        except VerifyMismatchError:
            return False
        return True

    def hash(self, value: str) -> str:
        """Создание хэша из строки"""
        return self.password_hasher.hash(value)


class UsersAlchemyRepo(UsersAbstractRepo, AlchemyBaseRepo):
    async def update_permissions(self) -> None:
        codes = PermissionDomainEnum.all_paths()
        async with self.session_manager.use_transaction() as session:
            existing = set((await session.scalars(select(Permission.code))).all())
            to_insert = [Permission(code=code) for code in codes if code not in existing]
            if to_insert:
                session.add_all(to_insert)
            await session.flush()

            permissions_by_code = {p.code: p for p in (await session.scalars(select(Permission))).all()}
            roles_by_name = {
                r.name: r for r in (await session.scalars(select(Role).options(selectinload(Role.permissions)))).all()
            }
            for role_name, path_members in user_roles.items():
                role = roles_by_name.get(role_name)
                if role is None:
                    role = Role(name=role_name)
                    session.add(role)
                    roles_by_name[role_name] = role
                permission_codes = [str(member) for member in path_members]
                role.permissions = [permissions_by_code[code] for code in permission_codes]

    async def create_superuser(self, email: str, password_hash: str) -> int:
        async with self.session_manager.use_transaction() as session:
            user_id = await session.scalar(select(User.id).where(User.email == email))
            if user_id is not None:
                return user_id
            admin_role_id = await session.scalar(
                select(Role.id).where(Role.name == RoleEnum.admin.value),
            )
            repo_user = User(email=email, password_hash=password_hash, role_id=admin_role_id)
            session.add(repo_user)
            await session.flush()
            return repo_user.id
