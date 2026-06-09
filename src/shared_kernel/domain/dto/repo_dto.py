from dataclasses import dataclass


@dataclass(frozen=True)
class RepoInput:
    pass


@dataclass(frozen=True)
class RepoOutput:
    pass


@dataclass(frozen=True)
class ObjectsExistRepoOutput(RepoOutput):
    is_exist: bool
    missing_ids: tuple[int, ...] | None
