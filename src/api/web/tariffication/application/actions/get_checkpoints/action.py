from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_checkpoints.query import GetCheckpointsQuery
from src.api.web.tariffication.application.actions.get_checkpoints.result import GetCheckpointsResult
from src.api.web.tariffication.application.repositories.checkpoints import CheckpointsForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.checkpoints import CheckpointsRepoOutput


class GetCheckpointsAction(AbstractQueryAction[CheckpointsForReadAbstractRepo, None]):
    async def execute_query(self, query: GetCheckpointsQuery) -> GetCheckpointsResult:
        async with self.uow.use_session():
            try:
                checkpoints_dto: CheckpointsRepoOutput = await self.repo.get_checkpoints(query.to_repo_dto())
            except Exception:
                self.logger.error('Ошибка при получении списка КПП')
                raise

        return GetCheckpointsResult.from_repo_dto(dto=checkpoints_dto)
