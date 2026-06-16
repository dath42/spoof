from src.api.web.tariffication.v1.product_groups.schemas import ProductGroupPayloadSchema
from src.shared_kernel.adapters.schemas.base import InputSchema
from src.tariffication.application.product_groups.actions.create.command import CreateProductGroupCommand


class CreateProductGroupRequest(ProductGroupPayloadSchema, InputSchema):
    """Запрос создания группы товаров."""

    def to_command(self) -> CreateProductGroupCommand:
        return CreateProductGroupCommand(
            name=self.name,
            is_all_products_in_group_required=self.is_all_products_in_group_required,
            nomenclature_ids=tuple(self.nomenclature_ids) if self.nomenclature_ids else None,
            parent_id=self.parent_id,
        )
