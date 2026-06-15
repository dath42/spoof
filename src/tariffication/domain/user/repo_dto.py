from dataclasses import dataclass
from uuid import UUID

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class CreateUserRepoInput(RepoInput):
    id: int
    email: str


@dataclass(frozen=True)
class CreateUserRepoOutput(RepoOutput):
    id: int
    email: str
    responsible_person_guid: UUID
