from typing import Self

from pydantic import Field

from src.api.web.tariffication.application.actions.get_product_group.result import GetProductGroupResult
from src.api.web.tariffication.common_schemas import NomenclatureSchema, ParentSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema


class GetProductGroupResponse(IDSchema, OutputSchema):
    """Детальная информация по группе товаров."""

    name: str = Field(description='Название группы товаров', json_schema_extra={'example': 'XPS'})
    code: str = Field(description='Код группы товаров', json_schema_extra={'example': '12345678'})
    is_all_products_in_group_required: bool = Field(
        description='Обязательное наличие всех товаров из группы',
        json_schema_extra={'example': True},
    )
    parent: ParentSchema | None = Field(description='Родитель', default=None)
    nomenclatures: list[NomenclatureSchema] = Field(description='Номенклатуры')
    is_archived: bool = Field(description='Признак архивности', json_schema_extra={'example': False})

    @classmethod
    def from_result(cls: type[Self], dto: GetProductGroupResult) -> Self:
        return cls(
            id=dto.id,
            code=dto.code,
            name=dto.name,
            is_all_products_in_group_required=dto.is_all_products_in_group_required,
            is_archived=dto.is_archived,
            parent=ParentSchema(id=dto.parent.id, name=dto.parent.name) if dto.parent else None,
            nomenclatures=[
                NomenclatureSchema(id=nomenclature.id, name=nomenclature.name) for nomenclature in dto.nomenclatures
            ],
        )
