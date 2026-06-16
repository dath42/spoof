from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_checkpoints.result import GetCheckpointsResult


class CheckpointSchema(BaseSchema):
    """Схема КПП"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование КПП', json_schema_extra={'example': 'КПП Западный'})


class GetCheckpointsResponse(OutputSchema):
    """Список КПП"""

    checkpoints: list[CheckpointSchema] = Field(description='Контрольно-пропускные пункты')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetCheckpointsResult) -> Self:
        return cls(
            checkpoints=[
                CheckpointSchema(
                    id=checkpoint.id,
                    name=checkpoint.name,
                )
                for checkpoint in dto.checkpoints
            ],
            total_count=dto.total_count,
        )
