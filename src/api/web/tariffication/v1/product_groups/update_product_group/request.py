from pydantic import Field

from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema
from src.tariffication.application.product_groups.actions.update.command import UpdateProductGroupCommand


class UpdateProductGroupRequest(IDSchema, InputSchema):
    """Запрос обновления группы товаров."""

    name: str | None = Field(
        description='Название',
        default=None,
        json_schema_extra={'example': 'XPS'},
        min_length=1,
        max_length=100,
    )
    is_all_products_in_group_required: bool | None = Field(
        description='Обязательное наличие всех товаров из группы',
        default=None,
    )
    nomenclature_ids: list[int] | None = Field(
        description='Идентификаторы номенклатур',
        json_schema_extra={'example': [101, 102]},
        default=None,
    )
    parent_id: int | None = Field(
        default=None,
        description='ID родителя',
        json_schema_extra={'example': 1123},
        ge=1,
        alias='parentID',
    )
    is_archived: bool | None = Field(description='Признак архивности', default=None)

    def to_command(self) -> UpdateProductGroupCommand:
        return UpdateProductGroupCommand(
            id=self.id,
            name=self.name,
            is_all_products_in_group_required=self.is_all_products_in_group_required,
            nomenclature_ids=tuple(self.nomenclature_ids) if self.nomenclature_ids else None,
            parent_id=self.parent_id,
            is_archived=self.is_archived,
        )
