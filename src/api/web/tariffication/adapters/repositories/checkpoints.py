from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.orm import InstrumentedAttribute

from src.api.web.tariffication.application.actions.get_checkpoints.sorting_enum import CheckpointsSortingEnum
from src.api.web.tariffication.application.repo_dto.checkpoints import (
    CheckpointForListRepoDTO,
    CheckpointsRepoOutput,
)
from src.api.web.tariffication.application.repositories.checkpoints import CheckpointsForReadAbstractRepo
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import Checkpoint


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.checkpoints import GetCheckpointsRepoInput


class CheckpointsForReadAlchemyRepo(CheckpointsForReadAbstractRepo, AlchemyBaseRepo):
    CHECKPOINTS_SORTING_MAP: ClassVar[dict[CheckpointsSortingEnum, InstrumentedAttribute]] = {
        CheckpointsSortingEnum.ID: Checkpoint.id,
        CheckpointsSortingEnum.NAME: Checkpoint.name,
    }

    async def get_checkpoints(self, dto: GetCheckpointsRepoInput) -> CheckpointsRepoOutput:
        search_filters = [Checkpoint.is_archived.is_(False)]

        if dto.search_str:
            search_filters.append(Checkpoint.name.icontains(dto.search_str.strip(), autoescape=True))

        base_stmt = select(
            Checkpoint.id,
            Checkpoint.name,
        ).where(and_(True, *search_filters))

        sorting_expressions = alchemy_sorter(dto.sort_fields, self.CHECKPOINTS_SORTING_MAP)
        sorted_stmt = base_stmt.order_by(*sorting_expressions, Checkpoint.id.asc())
        paginated_stmt = alchemy_paginator(stmt=sorted_stmt, pagination=dto.pagination)

        async with self.session_manager.use_session() as session:
            total_count = await session.scalar(select(func.count()).select_from(base_stmt.subquery()))
            result_rows = (await session.execute(paginated_stmt)).all()

        return CheckpointsRepoOutput(
            checkpoints=tuple(
                CheckpointForListRepoDTO(
                    id=row.id,
                    name=row.name,
                )
                for row in result_rows
            ),
            total_count=total_count,
        )


class CheckpointsForReadInMemoryRepo(CheckpointsForReadAbstractRepo):
    CHECKPOINTS_SORTING_MAP: ClassVar[dict[CheckpointsSortingEnum, str]] = {
        CheckpointsSortingEnum.ID: 'id',
        CheckpointsSortingEnum.NAME: 'name',
    }

    def __init__(self) -> None:
        super().__init__()
        self.checkpoints: list[dict[str, int | str | bool | UUID | None]] = []

    async def get_checkpoints(self, dto: GetCheckpointsRepoInput) -> CheckpointsRepoOutput:
        search_value = dto.search_str.strip().lower() if dto.search_str else None
        filtered = [
            checkpoint
            for checkpoint in self.checkpoints
            if not checkpoint.get('is_archived') and (not search_value or search_value in checkpoint['name'].lower())
        ]
        sorted_checkpoints = self._sort_checkpoints(filtered, dto.sort_fields)
        total_count = len(sorted_checkpoints)
        paginated = self._paginate_checkpoints(sorted_checkpoints, dto.pagination)
        return CheckpointsRepoOutput(
            checkpoints=tuple(
                CheckpointForListRepoDTO(
                    id=cp['id'],
                    name=cp['name'],
                )
                for cp in paginated
            ),
            total_count=total_count,
        )

    @classmethod
    def _sort_checkpoints(
        cls,
        checkpoints: list[dict[str, int | str | bool | UUID | None]],
        sort_fields: list[CheckpointsSortingEnum] | None,
    ) -> list[dict[str, int | str | bool | UUID | None]]:
        if not sort_fields:
            return sorted(checkpoints, key=lambda item: item['id'])

        sorted_checkpoints = list(checkpoints)
        for sort_field in reversed(sort_fields):
            original = type(sort_field)(sort_field.original_value)
            attr_name = cls.CHECKPOINTS_SORTING_MAP[original]
            reverse = sort_field.is_descending or False
            sorted_checkpoints.sort(key=lambda item, name=attr_name: item[name], reverse=reverse)
        return sorted_checkpoints

    @staticmethod
    def _paginate_checkpoints(
        checkpoints: list[dict[str, int | str | bool | UUID | None]],
        pagination: PageSizePagination,
    ) -> list[dict[str, int | str | bool | UUID | None]]:
        start = pagination.size * (pagination.page - 1)
        return checkpoints[start : start + pagination.size]
