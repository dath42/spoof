from dataclasses import dataclass

from src.api.web.users.common_enums import UserRoleEnum
from src.shared_kernel.domain.dto.repo_dto import RepoOutput


@dataclass(frozen=True)
class GetUserProfileRepoOutput(RepoOutput):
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
