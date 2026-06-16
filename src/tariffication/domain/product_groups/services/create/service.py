from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.product_groups.repo import ProductGroupsAbstractRepo
from src.tariffication.domain.product_groups.repo_dto import CreateProductGroupRepoInput
from src.tariffication.domain.product_groups.services.create.argument import CreateProductGroupArgument
from src.tariffication.domain.product_groups.services.create.domain_event import ProductGroupCreatedDomainEvent
from src.tariffication.domain.product_groups.services.create.result import (
    CreateProductGroupDomainResult,
    CreateProductGroupResultDTO,
)
from src.tariffication.domain.product_groups.services.rules import (
    NomenclaturesExist,
    ProductGroupWithParentAndNomenclaturesNotExists,
)


class CreateProductGroupDomainService(AbstractDomainService[ProductGroupsAbstractRepo]):
    """Создание группы товаров"""

    async def execute(self, argument: CreateProductGroupArgument) -> CreateProductGroupDomainResult:
        await self.check_rules(
            rules=[
                ProductGroupWithParentAndNomenclaturesNotExists(
                    name=argument.name,
                    parent_id=argument.parent_id,
                    nomenclature_ids=argument.nomenclature_ids,
                    repo=self.repo,
                ),
                NomenclaturesExist(nomenclature_ids=argument.nomenclature_ids, repo=self.repo),
            ],
        )
        result = await self.repo.create(
            dto=CreateProductGroupRepoInput(
                name=argument.name,
                is_all_products_in_group_required=argument.is_all_products_in_group_required,
                nomenclature_ids=argument.nomenclature_ids,
                parent_id=argument.parent_id,
                is_external=argument.is_external,
            ),
        )
        return CreateProductGroupDomainResult(
            data=CreateProductGroupResultDTO(id=result.id),
            events=[
                ProductGroupCreatedDomainEvent(
                    id=result.id,
                    name=result.name,
                    is_all_products_required=result.is_all_products_required,
                    parent_id=result.parent_id,
                    is_external=result.is_external,
                    is_archived=result.is_archived,
                    guid=result.guid,
                    created_at=result.created_at,
                    nomenclature_ids=result.nomenclature_ids,
                ),
            ],
            message=f'Создана группа товаров id={result.id}, name: {result.name}',
        )
