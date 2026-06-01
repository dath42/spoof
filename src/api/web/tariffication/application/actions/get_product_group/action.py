from __future__ import annotations

from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_product_group.query import GetProductGroupQuery
from src.api.web.tariffication.application.actions.get_product_group.result import GetProductGroupResult
from src.api.web.tariffication.application.repositories.product_groups import ProductGroupsForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.product_groups import ProductGroupRepoOutput


class GetProductGroupAction(AbstractQueryAction[ProductGroupsForReadAbstractRepo, None]):
    """Action для получения детальной информации по группе товаров"""

    async def execute_query(self, query: GetProductGroupQuery) -> GetProductGroupResult:
        try:
            async with self.uow.use_session():
                product_group_repo_dto: ProductGroupRepoOutput = await self.repo.get_product_group_by_id(
                    dto=query.to_repo_dto(),
                )
        except Exception:
            self.logger.error('При получении детальной информации по группе товаров произошла ошибка')
            raise

        return GetProductGroupResult.from_repo_dto(dto=product_group_repo_dto)
