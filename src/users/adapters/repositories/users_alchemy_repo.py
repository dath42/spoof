from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.users.adapters.db.models.users import Permission, Role
from src.users.domain.permissions import PermissionDomainEnum
from src.users.domain.repo import UsersAbstractRepo
from src.users.domain.roles import user_roles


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
