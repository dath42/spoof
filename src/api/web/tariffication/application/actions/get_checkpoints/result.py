from __future__ import annotations

from dataclasses import dataclass
from typing import Self

from src.api.web.tariffication.application.repo_dto.checkpoints import CheckpointsRepoOutput
from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class CheckpointResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetCheckpointsResult(Result):
    checkpoints: tuple[CheckpointResultDTO, ...]
    total_count: int

    @classmethod
    def from_repo_dto(cls: type[Self], dto: CheckpointsRepoOutput) -> Self:
        return cls(
            checkpoints=tuple(
                CheckpointResultDTO(
                    id=checkpoint.id,
                    name=checkpoint.name,
                )
                for checkpoint in dto.checkpoints
            ),
            total_count=dto.total_count,
        )
