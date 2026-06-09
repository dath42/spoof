from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_product_group_parents.result import GetProductGroupParentsResult
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.tariffication.application.repo_dto.product_groups import GetProductGroupParentsRepoInput
from src.api.web.tariffication.application.repositories.product_groups import ProductGroupsForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_product_group_parents.query import (
        GetProductGroupParentsQuery,
    )
    from src.api.web.tariffication.application.repo_dto.product_groups import ProductGroupParentsRepoOutput


class GetProductGroupParentsAction(
    AbstractQueryAction[ProductGroupsForReadAbstractRepo, TarifficationApiApplicationConfig],
):
    config: TarifficationApiApplicationConfig

    async def execute_query(self, query: GetProductGroupParentsQuery) -> GetProductGroupParentsResult:
        async with self.uow.use_session():
            try:
                product_group_parents_dto: ProductGroupParentsRepoOutput = await self.repo.get_product_group_parents(
                    dto=GetProductGroupParentsRepoInput(max_nesting_depth=self.config.max_nesting_depth)
                )
            except Exception:
                self.logger.error('Ошибка при получении папочной структуры групп товаров')
                raise

        return GetProductGroupParentsResult.from_repo_dto(dto=product_group_parents_dto)
