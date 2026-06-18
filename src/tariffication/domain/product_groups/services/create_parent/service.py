from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.product_groups.repo import ProductGroupsAbstractRepo
from src.tariffication.domain.product_groups.repo_dto import CreateProductGroupParentRepoInput
from src.tariffication.domain.product_groups.services.create_parent.argument import CreateProductGroupParentArgument
from src.tariffication.domain.product_groups.services.create_parent.domain_event import (
    ProductGroupParentCreatedDomainEvent,
)
from src.tariffication.domain.product_groups.services.create_parent.result import (
    CreateProductGroupParentDomainResult,
    CreateProductGroupParentResultDTO,
)
from src.tariffication.domain.product_groups.services.rules import ProductGroupParentNotMaximumNestedDepth


class CreateProductGroupParentDomainService(AbstractDomainService[ProductGroupsAbstractRepo]):
    """Создание папки для групп товаров"""

    async def execute(self, argument: CreateProductGroupParentArgument) -> CreateProductGroupParentDomainResult:
        if argument.parent_id is not None:
            parent_dto = await self.repo.get_product_group_parent(parent_id=argument.parent_id)
            await self.check_rule(
                rule=ProductGroupParentNotMaximumNestedDepth(
                    parent_id=parent_dto.id,
                    nested_depth=parent_dto.nested_depth,
                    max_nesting_depth=argument.max_nesting_depth,
                ),
            )

        result = await self.repo.create_parent(
            dto=CreateProductGroupParentRepoInput(
                name=argument.name,
                parent_id=argument.parent_id,
                nested_depth=parent_dto.nested_depth + 1 if argument.parent_id else 0,
            ),
        )
        return CreateProductGroupParentDomainResult(
            data=CreateProductGroupParentResultDTO(id=result.id),
            events=[
                ProductGroupParentCreatedDomainEvent(
                    id=result.id,
                    guid=result.guid,
                    name=result.name,
                    parent_id=result.parent_id,
                    created_at=result.created_at,
                    nested_depth=result.nested_depth,
                ),
            ],
            message=f'Создана папка для групп товаров id={result.id}, name: {result.name}',
        )
