from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_product_groups.result import GetProductGroupsResult
from src.api.web.tariffication.application.repositories.product_groups import ProductGroupsForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_product_groups.query import GetProductGroupsQuery
    from src.api.web.tariffication.application.repo_dto.product_groups import ProductGroupsRepoOutput


class GetProductGroupsAction(AbstractQueryAction[ProductGroupsForReadAbstractRepo, None]):
    async def execute_query(self, query: GetProductGroupsQuery) -> GetProductGroupsResult:
        async with self.uow.use_session():
            try:
                product_groups_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(query.to_repo_dto())
            except Exception:
                self.logger.error('Ошибка при получении списка групп товаров')
                raise

        return GetProductGroupsResult.from_repo_dto(dto=product_groups_dto)
