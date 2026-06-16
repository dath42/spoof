from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.product_groups.repo import ProductGroupsAbstractRepo
from src.tariffication.domain.product_groups.repo_dto import UpdateProductGroupRepoInput
from src.tariffication.domain.product_groups.services.rules import (
    NomenclaturesExist,
    ProductGroupWithParentAndNomenclaturesNotExists,
)
from src.tariffication.domain.product_groups.services.update.argument import UpdateProductGroupArgument
from src.tariffication.domain.product_groups.services.update.domain_event import ProductGroupUpdatedDomainEvent
from src.tariffication.domain.product_groups.services.update.result import (
    UpdateProductGroupDomainResult,
    UpdateProductGroupResultDTO,
)


class UpdateProductGroupDomainService(AbstractDomainService[ProductGroupsAbstractRepo]):
    """Обновление группы товаров"""

    async def execute(self, argument: UpdateProductGroupArgument) -> UpdateProductGroupDomainResult:
        product_group = await self.repo.get_by_id(product_group_id=argument.id)
        if argument.nomenclature_ids:
            await self.check_rule(
                rule=NomenclaturesExist(nomenclature_ids=argument.nomenclature_ids, repo=self.repo),
            )
        if argument.name or argument.parent_id or argument.nomenclature_ids:
            await self.check_rule(
                rule=ProductGroupWithParentAndNomenclaturesNotExists(
                    name=argument.name if argument.name else product_group.name,
                    parent_id=argument.parent_id if argument.parent_id else product_group.parent_id,
                    nomenclature_ids=(
                        argument.nomenclature_ids if argument.nomenclature_ids else product_group.nomenclature_ids
                    ),
                    repo=self.repo,
                ),
            )

        result = await self.repo.update(
            dto=UpdateProductGroupRepoInput(
                id=argument.id,
                name=argument.name,
                is_all_products_required=argument.is_all_products_in_group_required,
                nomenclature_ids=argument.nomenclature_ids,
                parent_id=argument.parent_id,
                is_archived=argument.is_archived,
            ),
        )
        return UpdateProductGroupDomainResult(
            data=UpdateProductGroupResultDTO(id=result.id),
            events=[
                ProductGroupUpdatedDomainEvent(
                    id=result.id,
                    name=argument.name,
                    is_all_products_required=argument.is_all_products_in_group_required,
                    parent_id=argument.parent_id,
                    is_external=result.is_external,
                    is_archived=argument.is_archived,
                    guid=result.guid,
                    updated_at=result.updated_at,
                    nomenclature_ids=result.nomenclature_ids,
                ),
            ],
            message=f'Обновлена группа товаров id={result.id}, name: {result.name}',
        )
