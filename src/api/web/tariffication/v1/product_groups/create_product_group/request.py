from src.api.web.tariffication.v1.product_groups.schemas import ProductGroupPayloadSchema
from src.shared_kernel.adapters.schemas.base import InputSchema


class CreateProductGroupRequest(ProductGroupPayloadSchema, InputSchema):
    """Запрос создания группы товаров."""
