from pydantic import Field

from src.api.web.tariffication.common_schemas import NomenclatureSchema, ParentSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema


class GetProductGroupSchema(IDSchema, OutputSchema):
    """Детальная информация по группе товаров."""

    name: str = Field(description='Название', json_schema_extra={'example': 'XPS'})
    is_all_products_in_group_required: bool = Field(
        description='Обязательное наличие всех товаров из группы',
    )
    parent: ParentSchema = Field(description='Родитель')
    nomenclatures: list[NomenclatureSchema] = Field(description='Номенклатуры')
    is_archived: bool = Field(description='Признак архивности')
