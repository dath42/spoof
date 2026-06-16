from pydantic import Field

from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema


class ProductGroupPayloadSchema(ParentIDSchema, BaseSchema):
    """Общие поля тела запроса для создания и обновления группы товаров."""

    name: str = Field(description='Название', json_schema_extra={'example': 'XPS'}, min_length=1, max_length=100)
    is_all_products_in_group_required: bool = Field(
        description='Обязательное наличие всех товаров из группы',
    )
    nomenclature_ids: list[int] = Field(
        description='Идентификаторы номенклатур',
        json_schema_extra={'example': [101, 102]},
    )
