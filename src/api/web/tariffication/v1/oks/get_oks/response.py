from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_oks.result import GetOksResult, OksResultDTO


class OksSchema(BaseSchema):
    """Схема ОКС подразделения"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование ОКС', json_schema_extra={'example': 'ОКС Северный'})


class GetOksResponse(OutputSchema):
    """Список ОКС подразделений"""

    oks: list[OksSchema] = Field(description='ОКС подразделения')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetOksResult) -> Self:
        return cls(
            oks=[cls._map_oks(item) for item in dto.oks],
            total_count=dto.total_count,
        )

    @classmethod
    def _map_oks(cls, item: OksResultDTO) -> OksSchema:
        return OksSchema(
            id=item.id,
            name=item.name,
        )
