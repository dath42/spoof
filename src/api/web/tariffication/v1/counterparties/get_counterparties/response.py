from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_counterparties.result import (
        CounterpartyResultDTO,
        GetCounterpartiesResult,
    )


class CounterpartySchema(BaseSchema):
    """Схема контрагента"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование', json_schema_extra={'example': 'ООО Ромашка'})
    full_name: str = Field(
        description='Сокращенное название',
        json_schema_extra={'example': 'Ромашка'},
    )
    inn: str = Field(description='ИНН', json_schema_extra={'example': '7707083893'})
    kpp: str | None = Field(default=None, description='КПП', json_schema_extra={'example': '770701001'})


class GetCounterpartiesResponse(OutputSchema):
    """Список контрагентов"""

    counterparties: list[CounterpartySchema] = Field(description='Контрагенты')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetCounterpartiesResult) -> Self:
        return cls(
            counterparties=[cls._map_counterparty(item) for item in dto.counterparties],
            total_count=dto.total_count,
        )

    @classmethod
    def _map_counterparty(cls, item: CounterpartyResultDTO) -> CounterpartySchema:
        return CounterpartySchema(
            id=item.id,
            name=item.name,
            full_name=item.full_name,
            inn=item.inn,
            kpp=item.kpp,
        )
