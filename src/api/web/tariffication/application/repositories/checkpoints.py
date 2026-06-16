from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING

from src.shared_kernel.domain.abstract_repo import AbstractRepo


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.checkpoints import (
        CheckpointsRepoOutput,
        GetCheckpointsRepoInput,
    )


class CheckpointsForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_checkpoints(self, dto: GetCheckpointsRepoInput) -> CheckpointsRepoOutput:
        pass
