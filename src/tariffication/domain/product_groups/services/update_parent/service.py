from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.product_groups.repo import ProductGroupsAbstractRepo
from src.tariffication.domain.product_groups.repo_dto import UpdateProductGroupParentRepoInput
from src.tariffication.domain.product_groups.services.rules import ProductGroupParentNotMaximumNestedDepth
from src.tariffication.domain.product_groups.services.update_parent.argument import UpdateProductGroupParentArgument
from src.tariffication.domain.product_groups.services.update_parent.domain_event import (
    ProductGroupParentUpdatedDomainEvent,
)
from src.tariffication.domain.product_groups.services.update_parent.result import (
    UpdateProductGroupParentDomainResult,
    UpdateProductGroupParentResultDTO,
)


class UpdateProductGroupParentDomainService(AbstractDomainService[ProductGroupsAbstractRepo]):
    """Обновление папки для групп товаров"""

    async def execute(self, argument: UpdateProductGroupParentArgument) -> UpdateProductGroupParentDomainResult:
        updating_parent_dto = await self.repo.get_product_group_parent(parent_id=argument.id)
        if argument.parent_id is not None:
            parent_dto = await self.repo.get_product_group_parent(parent_id=argument.parent_id)
            await self.check_rule(
                rule=ProductGroupParentNotMaximumNestedDepth(
                    parent_id=parent_dto.id,
                    nested_depth=parent_dto.nested_depth,
                    max_nesting_depth=argument.max_nesting_depth,
                ),
            )

        result = await self.repo.update_parent(
            dto=UpdateProductGroupParentRepoInput(
                id=argument.id,
                name=argument.name,
                parent_id=argument.parent_id,
                nested_depth=parent_dto.nested_depth + 1 if argument.parent_id else updating_parent_dto.nested_depth,
            ),
        )
        return UpdateProductGroupParentDomainResult(
            data=UpdateProductGroupParentResultDTO(id=result.id),
            events=[
                ProductGroupParentUpdatedDomainEvent(
                    id=result.id,
                    guid=result.guid,
                    name=argument.name,
                    parent_id=argument.parent_id,
                    updated_at=result.updated_at,
                    nested_depth=result.nested_depth if argument.parent_id else None,
                ),
            ],
            message=f'Обновлена папка для групп товаров id={result.id}, name: {result.name}',
        )
