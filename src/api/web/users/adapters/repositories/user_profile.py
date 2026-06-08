from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import joinedload, load_only, selectinload

from src.api.web.users.application.repo_dto.user_profile import GetUserProfileRepoOutput
from src.api.web.users.application.repositories.user_profile import UserProfileForReadAbstractRepo
from src.api.web.users.common_enums import UserRoleEnum
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.users.adapters.db.models.users import Permission, Role, User
from src.users.domain.roles import RoleEnum


MAP_REPO_ROLE_ENUM_TO_ROLE_ENUM: dict[str, UserRoleEnum] = {
    RoleEnum.logist_oks.value: UserRoleEnum.LOGIST_OKS,
    RoleEnum.logist_kc.value: UserRoleEnum.LOGIST_KC,
    RoleEnum.manager_oks.value: UserRoleEnum.MANAGER_OKS,
    RoleEnum.admin.value: UserRoleEnum.ADMIN,
    RoleEnum.doc_specialist.value: UserRoleEnum.DOC_SPECIALIST,
}


class UserProfileForReadAlchemyRepo(UserProfileForReadAbstractRepo, AlchemyBaseRepo):
    async def get_user_profile(self, user_id: int) -> GetUserProfileRepoOutput | None:
        output_dto = None
        async with self.session_manager.use_transaction() as session:
            stmt = (
                select(User)
                .options(
                    load_only(
                        User.id,
                        User.comment,
                        User.email,
                        User.first_name,
                        User.full_name,
                        User.last_name,
                        User.middle_name,
                        User.phone,
                        User.position,
                        User.role_id,
                    ),
                    joinedload(User.role).load_only(Role.name),
                    selectinload(User.permissions).load_only(Permission.id, Permission.code),
                )
                .where(
                    User.id == user_id,
                )
            )
            repo_user = (await session.scalars(stmt)).unique().one_or_none()
            permission_codes = {permission.code for permission in repo_user.permissions}
            output_dto = GetUserProfileRepoOutput(
                email=repo_user.email,
                last_name=repo_user.last_name,
                first_name=repo_user.first_name,
                middle_name=repo_user.middle_name,
                full_name=repo_user.full_name,
                phone=repo_user.phone,
                position=repo_user.position,
                comment=repo_user.comment,
                role=MAP_REPO_ROLE_ENUM_TO_ROLE_ENUM[repo_user.role.name],
                permissions=permission_codes,
            )
        return output_dto


class UserProfileForReadInMemoryRepo(UserProfileForReadAbstractRepo):
    def __init__(self) -> None:
        super().__init__()
        self.objects: dict[int, GetUserProfileRepoOutput] = {}

    async def get_user_profile(self, user_id: int) -> GetUserProfileRepoOutput:
        return self.objects[user_id]
