from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput
from src.users.domain.roles import RoleEnum


@dataclass(frozen=True)
class LoginRepoOutput(RepoOutput):
    user_id: int
    email: str
    session_token: UUID
    expires_at: datetime


@dataclass(frozen=True)
class LoginRepoInput(RepoInput):
    email: str
    first_name: str | None
    last_name: str | None
    patronymic: str | None
    tn_id: str | None
    phone: str | None
    position: str | None
    expires_at: int | None
    refresh_token: str


@dataclass(frozen=True)
class DigitalProfileRepoOutput(RepoOutput):
    email: str
    refresh_token: str
    exp: int
    iat: int
    department: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    description: str | None = None
    position: str | None = None
    patronymic: str | None = None
    phone: str | None = None
    sid: str | None = None
    status: str | None = None
    timezone: str | None = None
    tn_id: str | None = None


@dataclass(frozen=True)
class GetSessionRepoOutput(RepoOutput):
    session_id: int
    user_id: int
    user_role: RoleEnum
    email: str
    permissions: set[str]
    full_name: str | None
    tn_id: UUID | None


@dataclass(frozen=True)
class GetRefreshTokenRepoOutput(RepoOutput):
    session_id: int
    refresh_token: str
