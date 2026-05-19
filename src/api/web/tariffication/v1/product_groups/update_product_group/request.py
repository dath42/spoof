from pydantic import Field

from src.api.web.tariffication.v1.product_groups.schemas import ProductGroupPayloadSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema


class UpdateProductGroupRequest(IDSchema, ProductGroupPayloadSchema, InputSchema):
    """Запрос обновления группы товаров."""

    is_archived: bool = Field(description='Признак архивности')
