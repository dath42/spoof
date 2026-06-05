from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, ClassVar

import sqlalchemy as sa

from src.api.web.tariffication.application.repo_dto.regions import RegionParentRepoDTO, RegionParentsRepoOutput
from src.api.web.tariffication.application.repositories.regions import RegionsForReadAbstractRepo
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.application.exceptions import NestingDepthError
from src.tariffication.adapters.db.models.reference_books import Region
from src.tariffication.domain.enums import RegionTypesEnum


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.regions import GetRegionParentsRepoInput


class RegionsForReadAlchemyRepo(RegionsForReadAbstractRepo, AlchemyBaseRepo):
    REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR: ClassVar[set[RegionTypesEnum]] = {
        RegionTypesEnum.DISTRICT,
        RegionTypesEnum.CITY,
        RegionTypesEnum.TOWN,
    }

    async def get_region_parents(self, dto: GetRegionParentsRepoInput) -> RegionParentsRepoOutput:
        stmt = sa.select(
            Region.id,
            Region.name,
            Region.region_id,
            Region.type,
        ).order_by(Region.id)

        async with self.session_manager.use_session() as session:
            result_rows = (await session.execute(stmt)).all()

        children_ids_by_parent: dict[int | None, list[int]] = defaultdict(list)
        row_by_id: dict[int, sa.Row] = {}
        for row in result_rows:
            row_by_id[row.id] = row
            children_ids_by_parent[row.region_id].append(row.id)

        return RegionParentsRepoOutput(
            regions=tuple(
                self._fill_region_parents_nested_structure(
                    region_id=root_region_id,
                    row_by_id=row_by_id,
                    children_ids_by_parent=children_ids_by_parent,
                    max_nesting_depth=dto.max_nesting_depth,
                )
                for root_region_id in children_ids_by_parent[None]
            ),
        )

    def _fill_region_parents_nested_structure(
        self,
        region_id: int,
        row_by_id: dict[int, sa.Row],
        children_ids_by_parent: dict[int | None, list[int]],
        max_nesting_depth: int,
        depth: int = 0,
    ) -> RegionParentRepoDTO:
        """Рекурсивно заполняет структуру вложенных папок регионов."""
        if depth > max_nesting_depth:
            raise NestingDepthError(f'Превышена максимальная глубина вложенности регионов: {region_id=}')

        row = row_by_id[region_id]
        return RegionParentRepoDTO(
            id=row.id,
            name=row.name,
            # к выбору разрешены регионы уровня "район" и мельче:
            is_allowed_for_query=row.type in self.REGION_TYPES_WHICH_QUERY_IS_ALLOWED_FOR,
            regions=tuple(
                self._fill_region_parents_nested_structure(
                    region_id=child_id,
                    row_by_id=row_by_id,
                    children_ids_by_parent=children_ids_by_parent,
                    max_nesting_depth=max_nesting_depth,
                    depth=depth + 1,
                )
                for child_id in children_ids_by_parent[region_id]
            ),
        )


class RegionsForReadInMemoryRepo(RegionsForReadAbstractRepo):
    def __init__(self) -> None:
        super().__init__()
        self.region_parents_dto: RegionParentsRepoOutput = RegionParentsRepoOutput(regions=tuple())

    async def get_region_parents(self, dto: GetRegionParentsRepoInput) -> RegionParentsRepoOutput:
        return self.region_parents_dto
