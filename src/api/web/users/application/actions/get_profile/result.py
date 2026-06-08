from __future__ import annotations

from dataclasses import dataclass
from typing import Self

from src.api.web.users.application.repo_dto.user_profile import GetUserProfileRepoOutput
from src.api.web.users.common_enums import UserRoleEnum
from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class GetUserProfileResult(Result):
    email: str
    last_name: str | None
    first_name: str | None
    middle_name: str | None
    full_name: str | None
    phone: str | None
    position: str | None
    comment: str | None
    role: UserRoleEnum
    permissions: set[str]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: GetUserProfileRepoOutput) -> Self:
        return cls(
            email=dto.email,
            last_name=dto.last_name,
            first_name=dto.first_name,
            middle_name=dto.middle_name,
            full_name=dto.full_name,
            phone=dto.phone,
            position=dto.position,
            comment=dto.comment,
            role=dto.role,
            permissions=set(dto.permissions),
        )
