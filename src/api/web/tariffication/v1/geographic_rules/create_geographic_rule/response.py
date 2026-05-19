from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema


class CreateGeographicRuleResponse(IDSchema, OutputSchema):
    """Ответ на запрос создания географического правила."""
