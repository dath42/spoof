from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema


class NomenclatureListItemSchema(IDSchema, BaseSchema):
    name: str = Field(description='Название', json_schema_extra={'example': 'Портландцемент'})


class GetNomenclaturesResponse(OutputSchema):
    nomenclatures: list[NomenclatureListItemSchema] = Field(description='Номенклатуры')
