from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import delete, or_, select, update
from sqlalchemy.orm import joinedload, load_only, selectinload

from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.users.adapters.db.models.users import Permission, Role, Session, User
from src.users.application.repo.dto import (
    GetRefreshTokenRepoOutput,
    GetSessionRepoOutput,
    LoginRepoInput,
    LoginRepoOutput,
)
from src.users.domain.enums import SessionStatusEnum
from src.users.domain.exceptions import UserNotFoundException
from src.users.domain.permissions import PermissionDomainEnum
from src.users.domain.repo import PasswordHasherAbstractRepo, UsersAbstractRepo
from src.users.domain.roles import RoleEnum, user_roles


class PasswordHasherArgon2Repo(PasswordHasherAbstractRepo):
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

    async def get_session(self, session_token: UUID) -> GetSessionRepoOutput | None:
        output_dto = None
        async with self.session_manager.use_session() as session:
            stmt = (
                select(Session)
                .options(
                    load_only(Session.id, Session.user_id),
                    joinedload(Session.user).options(
                        load_only(
                            User.id,
                            User.email,
                            User.full_name,
                            User.tn_id,
                            User.role_id,
                        ),
                        joinedload(User.role).load_only(Role.id, Role.name),
                        selectinload(User.permissions).load_only(Permission.id, Permission.code),
                    ),
                )
                .where(
                    Session.token == session_token,
                    Session.status == SessionStatusEnum.ACTIVE,
                    Session.expires_at > datetime.now(UTC),
                )
            )
            repo_session = (await session.scalars(stmt)).unique().one_or_none()
            if repo_session is not None:
                user = repo_session.user
                permission_codes = {permission.code for permission in user.permissions}
                output_dto = GetSessionRepoOutput(
                    session_id=repo_session.id,
                    user_id=user.id,
                    user_role=RoleEnum(user.role.name),
                    email=user.email,
                    permissions=permission_codes,
                    full_name=user.full_name,
                    tn_id=user.tn_id,
                )
        return output_dto

    async def revoke_session(self, session_id: int) -> None:
        async with self.session_manager.use_transaction() as session:
            await session.execute(
                update(Session)
                .where(Session.id == session_id)
                .values(
                    status=SessionStatusEnum.REVOKED,
                ),
            )

    async def expire_sessions(self) -> list[GetSessionRepoOutput]:
        expired_sessions = []
        async with self.session_manager.use_transaction() as session:
            stmt = (
                select(Session)
                .options(
                    load_only(Session.id, Session.user_id),
                    joinedload(Session.user).options(
                        load_only(
                            User.id,
                            User.email,
                            User.full_name,
                            User.tn_id,
                            User.role_id,
                        ),
                        joinedload(User.role).load_only(Role.id, Role.name),
                    ),
                )
                .where(
                    Session.status == SessionStatusEnum.ACTIVE,
                    Session.expires_at <= datetime.now(UTC),
                )
            )
            repo_sessions = await session.scalars(stmt)
            for repo_session in repo_sessions:
                user = repo_session.user
                expired_sessions.append(
                    GetSessionRepoOutput(
                        session_id=repo_session.id,
                        user_id=user.id,
                        user_role=RoleEnum(user.role.name),
                        email=user.email,
                        permissions=set(),
                        full_name=user.full_name,
                        tn_id=user.tn_id,
                    ),
                )
            if expired_sessions:
                stmt = (
                    update(Session)
                    .where(Session.id.in_([session.session_id for session in expired_sessions]))
                    .values(status=SessionStatusEnum.EXPIRED)
                )
                await session.execute(stmt)
        return expired_sessions

    async def cleanup_sessions(self) -> list[GetSessionRepoOutput]:
        cleaned_sessions = []
        async with self.session_manager.use_transaction() as session:
            stmt = (
                select(Session)
                .options(
                    load_only(Session.id, Session.user_id),
                    joinedload(Session.user).options(
                        load_only(
                            User.id,
                            User.email,
                            User.full_name,
                            User.tn_id,
                            User.role_id,
                        ),
                        joinedload(User.role).load_only(Role.id, Role.name),
                    ),
                )
                .where(
                    Session.status.in_(
                        [
                            SessionStatusEnum.REVOKED,
                            SessionStatusEnum.EXPIRED,
                            SessionStatusEnum.REPLACED,
                        ]
                    ),
                    Session.expires_at <= datetime.now(UTC) - timedelta(days=31),
                )
            )
            repo_sessions = await session.scalars(stmt)
            for repo_session in repo_sessions:
                user = repo_session.user
                cleaned_sessions.append(
                    GetSessionRepoOutput(
                        session_id=repo_session.id,
                        user_id=user.id,
                        user_role=RoleEnum(user.role.name),
                        email=user.email,
                        permissions=set(),
                        full_name=user.full_name,
                        tn_id=user.tn_id,
                    ),
                )
            if cleaned_sessions:
                stmt = delete(Session).where(Session.id.in_([session.session_id for session in cleaned_sessions]))
                await session.execute(stmt)
        return cleaned_sessions

    async def get_refresh_token(self, user_id: int) -> GetRefreshTokenRepoOutput:
        async with self.session_manager.use_transaction() as session:
            repo_session = await session.scalar(
                select(Session)
                .options(
                    load_only(Session.id, Session.refresh_token),
                )
                .where(
                    Session.user_id == user_id,
                    Session.status == SessionStatusEnum.ACTIVE,
                    Session.expires_at > datetime.now(UTC),
                ),
            )
        return GetRefreshTokenRepoOutput(
            session_id=repo_session.id,
            refresh_token=repo_session.refresh_token,
        )

    async def update_session_status_refreshed(self, session_id: int) -> None:
        async with self.session_manager.use_transaction() as session:
            await session.execute(
                update(Session)
                .where(Session.id == session_id)
                .values(
                    status=SessionStatusEnum.REPLACED,
                ),
            )

    async def login(self, user_data: LoginRepoInput) -> LoginRepoOutput:
        async with self.session_manager.use_transaction() as session:
            repo_user_id = await session.scalar(
                select(User.id).where(
                    User.email == user_data.email,
                    or_(User.is_active, User.tn_id.is_(None)),
                ),
            )
            if repo_user_id is None:
                raise UserNotFoundException(message=f'Пользователь с email={user_data.email} не найден в системе')
            await session.execute(
                update(User)
                .where(User.id == repo_user_id)
                .values(
                    first_name=user_data.first_name,
                    last_name=user_data.last_name,
                    middle_name=user_data.patronymic,
                    tn_id=user_data.tn_id,
                    phone=user_data.phone,
                    position=user_data.position,
                ),
            )
            repo_session_token = Session(
                user_id=repo_user_id,
                status=SessionStatusEnum.ACTIVE,
                token=uuid4(),
                expires_at=datetime.fromtimestamp(user_data.expires_at, tz=UTC),
                refresh_token=user_data.refresh_token,
            )
            session.add(repo_session_token)
        return LoginRepoOutput(
            user_id=repo_user_id,
            email=user_data.email,
            session_token=repo_session_token.token,
            expires_at=repo_session_token.expires_at,
        )


class UsersInMemoryRepo(UsersAbstractRepo):
    def __init__(self):
        super().__init__()
        self.users: dict[int, str] = {}
        self.sessions: dict[UUID, GetSessionRepoOutput] = {}
        self.refresh_tokens: dict[int, GetRefreshTokenRepoOutput] = {}

    async def update_permissions(self):
        pass

    async def create_superuser(self, email: str, password_hash: str) -> int:
        pass

    async def login(self, user_data: LoginRepoInput) -> LoginRepoOutput:
        repo_user_id = next(
            (user_id for user_id in self.users if self.users[user_id] == user_data.email),
            None,
        )
        if repo_user_id is None:
            raise UserNotFoundException(message=f'Пользователь с email={user_data.email} не найден в системе')
        session_token = uuid4()
        self.sessions[session_token] = GetSessionRepoOutput(
            session_id=len(self.sessions) + 1,
            user_id=repo_user_id,
            email=user_data.email,
            user_role=RoleEnum.admin,
            permissions=set(user_roles[RoleEnum.admin.value]),
            full_name=user_data.first_name,
            tn_id=uuid4(),
        )
        return LoginRepoOutput(
            user_id=repo_user_id,
            email=user_data.email,
            session_token=session_token,
            expires_at=datetime.fromtimestamp(user_data.expires_at, tz=UTC),
        )

    async def get_session(self, session_token: UUID) -> GetSessionRepoOutput | None:
        return self.sessions.get(session_token)

    async def revoke_session(self, session_id: int) -> None:
        pass

    async def get_refresh_token(self, user_id: int) -> GetRefreshTokenRepoOutput:
        return self.refresh_tokens[user_id]

    async def update_session_status_refreshed(self, session_id: int) -> None:
        pass

    async def cleanup_sessions(self) -> list[GetSessionRepoOutput]:
        return list(self.sessions.values())

    async def expire_sessions(self) -> list[GetSessionRepoOutput]:
        return list(self.sessions.values())
