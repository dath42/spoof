from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema


class CreateProductGroupResponse(IDSchema, OutputSchema):
    """Ответ на запрос создания группы товаров."""
