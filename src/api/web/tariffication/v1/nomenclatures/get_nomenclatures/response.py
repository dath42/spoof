from typing import Self

from pydantic import Field

from src.api.web.tariffication.application.actions.get_nomenclatures.result import GetNomenclaturesResult
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema


class NomenclatureListItemSchema(IDSchema, BaseSchema):
    name: str = Field(description='Название', json_schema_extra={'example': 'Портландцемент'})
    code: str = Field(description='Код', json_schema_extra={'example': '100200'})


class GetNomenclaturesResponse(OutputSchema):
    nomenclatures: list[NomenclatureListItemSchema] = Field(description='Номенклатуры')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls, dto: GetNomenclaturesResult) -> Self:
        return cls(
            total_count=dto.total_count,
            nomenclatures=[
                NomenclatureListItemSchema(
                    id=result_dto.id,
                    name=result_dto.name,
                    code=result_dto.code,
                )
                for result_dto in dto.nomenclatures
            ],
        )
