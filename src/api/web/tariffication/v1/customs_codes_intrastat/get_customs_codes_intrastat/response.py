from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_customs_codes_intrastat.result import (
        CustomsCodesIntrastatResultDTO,
        GetCustomsCodesIntrastatResult,
    )


class CustomsCodesIntrastatSchema(BaseSchema):
    """Схема таможенного кода Интрастат"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(
        description='Наименование таможенного кода',
        json_schema_extra={'example': '7208 10 00 00 - Плоский прокат'},
    )
    is_raw_materials: bool = Field(description='Признак сырья', json_schema_extra={'example': False})
    description: str | None = Field(
        default=None,
        description='Описание',
        json_schema_extra={'example': 'Плоский прокат из железа или нелегированной стали'},
    )


class GetCustomsCodesIntrastatResponse(OutputSchema):
    """Список таможенных кодов Интрастат"""

    customs_codes_intrastat: list[CustomsCodesIntrastatSchema] = Field(description='Таможенные коды Интрастат')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetCustomsCodesIntrastatResult) -> Self:
        return cls(
            customs_codes_intrastat=[cls._map_customs_code(item) for item in dto.customs_codes_intrastat],
            total_count=dto.total_count,
        )

    @classmethod
    def _map_customs_code(cls, item: CustomsCodesIntrastatResultDTO) -> CustomsCodesIntrastatSchema:
        return CustomsCodesIntrastatSchema(
            id=item.id,
            name=item.name,
            is_raw_materials=item.is_raw_materials,
            description=item.description,
        )
