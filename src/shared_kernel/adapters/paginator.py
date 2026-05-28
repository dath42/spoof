from __future__ import annotations

from typing import TYPE_CHECKING, overload

from sqlalchemy.sql.selectable import GenerativeSelect

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.adapters.db.session import get_session
from src.shared_kernel.adapters.exceptions import EmptySessionException
from src.shared_kernel.application.dto import PaginationResultDTO
from src.shared_kernel.application.pagination import PageSizePagination


if TYPE_CHECKING:
    from collections.abc import Sequence

    from sqlalchemy import ScalarResult, Select
    from sqlalchemy.ext.asyncio import AsyncSession


class AlchemyPaginator:
    """
    Обертка запроса на получение коллекции объектов. Автоматически применяет переданные параметры пагинации.
    """

    @overload
    def __call__[S: GenerativeSelect](self, stmt: S, pagination: PageSizePagination) -> S: ...

    @overload
    def __call__[M: Base](self, stmt: Sequence[M], pagination: PageSizePagination) -> list[M]: ...

    def __call__[S: GenerativeSelect, M: Base](
        self,
        stmt: S | Sequence[M],
        pagination: PageSizePagination,
    ) -> S | list[M]:
        start = pagination.size * (pagination.page - 1)

        if isinstance(stmt, GenerativeSelect):
            return stmt.offset(start).limit(pagination.size)

        return list(stmt)[start : start + pagination.size]


class AlchemyDistinctPaginator:
    """
    Автоматически выполняет запрос на получение объектов.
    Использует переданные параметры пагинации и отбирает только уникальные записи.
    Возвращает общее число объектов и список их id.
    """

    async def __call__(self, model: type[Base], stmt: Select, pagination: PageSizePagination) -> PaginationResultDTO:

        query_limit = (pagination.page - 1) * pagination.size + pagination.size
        instances_ids: list[int] = []
        processed_instances_ids: set[int] = set()

        stmt_ids_only = stmt.with_only_columns(model.id, maintain_column_froms=True)

        session: AsyncSession | None = get_session()
        if session is None:
            raise EmptySessionException('Транзакция не инициализирована.')

        stmt_result: ScalarResult[int] = await session.scalars(stmt_ids_only)

        for instance_id in stmt_result:
            if instance_id in processed_instances_ids:
                continue
            processed_instances_ids.add(instance_id)
            if len(processed_instances_ids) + pagination.size > query_limit and len(instances_ids) < pagination.size:
                instances_ids.append(instance_id)

        return PaginationResultDTO(
            id_list=instances_ids,
            total_count=len(processed_instances_ids),
        )


alchemy_paginator = AlchemyPaginator()
alchemy_distinct_paginator = AlchemyDistinctPaginator()
