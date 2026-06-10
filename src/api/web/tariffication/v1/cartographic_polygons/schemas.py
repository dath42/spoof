from pydantic import Field

from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema


class DeliveryPlaceSchema(IDSchema):
    """Место доставки (краткая схема)."""

    name: str = Field(description='Название', json_schema_extra={'example': 'Склад №1'})


class CartographicPolygonListItemSchema(IDSchema, BaseSchema):
    """Элемент списка картографических полигонов."""

    name: str = Field(description='Название', json_schema_extra={'example': 'Зона А'})
    delivery_place: DeliveryPlaceSchema = Field(description='Место доставки')
    priority: int = Field(description='Приоритет', json_schema_extra={'example': 10})
    is_archived: bool = Field(description='Признак архивности', json_schema_extra={'example': False})


class CartographicPolygonCreatePayloadSchema(ParentIDSchema, BaseSchema):
    """Общие поля тела запроса для создания картографического полигона."""

    name: str = Field(description='Название', json_schema_extra={'example': 'Зона А'}, min_length=1)
    delivery_place_id: int = Field(
        description='Идентификатор места доставки',
        json_schema_extra={'example': 1213},
        gt=0,
    )
    priority: int = Field(description='Приоритет', json_schema_extra={'example': 10})
    polygon: list[list[str]] = Field(
        description='Полигон: список координат точек',
        json_schema_extra={'example': [['32.125', '54.123'], ['32.166', '54.332']]},
    )
