from __future__ import annotations

import re
from collections import defaultdict
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import joinedload, load_only

from src.api.web.tariffication.application.repo_dto.geographic_rules import (
    GeographicRuleDeliveryPlaceRepoDTO,
    GeographicRuleParentDTO,
    GeographicRuleParentRepoDTO,
    GeographicRuleParentsRepoOutput,
    GeographicRuleRepoOutput,
)
from src.api.web.tariffication.application.repositories.geographic_rules import GeographicRulesForReadAbstractRepo
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.application.exceptions import NestingDepthError
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.extra_services_rates import GeographicRule, GeographicRuleParent
from src.tariffication.adapters.db.models.reference_books import Region


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.geographic_rules import (
        GetGeographicRuleParentsRepoInput,
        GetGeographicRuleRepoInput,
    )


class GeographicRulesForReadAlchemyRepo(GeographicRulesForReadAbstractRepo, AlchemyBaseRepo):
    async def get_geographic_rule_by_id(self, dto: GetGeographicRuleRepoInput) -> GeographicRuleRepoOutput:
        stmt = (
            sa.select(GeographicRule)
            .where(GeographicRule.id == dto.id)
            .options(
                joinedload(GeographicRule.region).load_only(Region.id, Region.name),
                joinedload(GeographicRule.parent).load_only(GeographicRuleParent.id, GeographicRuleParent.name),
                load_only(
                    GeographicRule.id,
                    GeographicRule.name,
                    GeographicRule.priority,
                    GeographicRule.polygon,
                    GeographicRule.is_archived,
                ),
            )
        )
        async with self.session_manager.use_session() as session:
            result = await session.execute(stmt)
            try:
                repo_geographic_rule: GeographicRule = result.scalar_one()
            except sa.exc.NoResultFound as exc:
                raise NotFoundException(f'Географическое правило id: {dto.id} не найдено.') from exc

            return GeographicRuleRepoOutput(
                id=repo_geographic_rule.id,
                name=repo_geographic_rule.name,
                priority=repo_geographic_rule.priority,
                polygon=self._parse_polygon_string(repo_geographic_rule.polygon),
                is_archived=repo_geographic_rule.is_archived,
                delivery_place=GeographicRuleDeliveryPlaceRepoDTO(
                    id=repo_geographic_rule.region.id,
                    name=repo_geographic_rule.region.name,
                ),
                parent=GeographicRuleParentRepoDTO(
                    id=repo_geographic_rule.parent.id,
                    name=repo_geographic_rule.parent.name,
                )
                if repo_geographic_rule.parent
                else None,
            )

    async def get_geographic_rule_parents(
        self,
        dto: GetGeographicRuleParentsRepoInput,
    ) -> GeographicRuleParentsRepoOutput:
        stmt = sa.select(
            GeographicRuleParent.id,
            GeographicRuleParent.name,
            GeographicRuleParent.parent_id,
        ).order_by(GeographicRuleParent.id)

        async with self.session_manager.use_session() as session:
            result_rows = (await session.execute(stmt)).all()

        children_ids_by_parent: dict[int | None, list[int]] = defaultdict(list)
        row_by_id: dict[int, sa.Row] = {}
        for row in result_rows:
            row_by_id[row.id] = row
            children_ids_by_parent[row.parent_id].append(row.id)

        def _to_dto(parent_id: int, depth: int = 0) -> GeographicRuleParentDTO:
            """Рекурсивно заполняет структуру вложенных папок."""
            if depth > dto.max_nesting_depth:
                raise NestingDepthError(f'Превышена максимальная глубина вложенности папок: {parent_id=}.')

            row = row_by_id[parent_id]
            return GeographicRuleParentDTO(
                id=row.id,
                name=row.name,
                children=tuple(_to_dto(child_id, depth + 1) for child_id in children_ids_by_parent[parent_id]),
            )

        return GeographicRuleParentsRepoOutput(
            parents=tuple(_to_dto(root_parent_id) for root_parent_id in children_ids_by_parent[None]),
        )

    @staticmethod
    def _parse_polygon_string(polygon: str) -> tuple[tuple[str, str], ...]:
        """Парсит стоку координатных точек в список, состоящий из отдельных пар [широта, долгота]."""
        # удаляем все возможные пробелы:
        polygon_without_spaces = re.sub(r'\s+', '', polygon)
        # находим все пары координат:
        coordinate_pairs: list[str] = re.findall(r'\[([^,]+),([^\]]+)\]', polygon_without_spaces)

        return tuple((longitude, latitude) for longitude, latitude in coordinate_pairs)


class GeographicRulesForReadInMemoryRepo(GeographicRulesForReadAbstractRepo):
    def __init__(self) -> None:
        super().__init__()
        self.georgaphic_rule_dto_list: list[GeographicRuleRepoOutput] = []
        self.geographic_rule_parents_dto: GeographicRuleParentsRepoOutput = GeographicRuleParentsRepoOutput(parents=[])

    async def get_geographic_rule_by_id(self, dto: GetGeographicRuleRepoInput) -> GeographicRuleRepoOutput:
        try:
            return next(filter(lambda x: x.id == dto.id, self.georgaphic_rule_dto_list))
        except StopIteration as exc:
            raise NotFoundException(f'Географическое правило id: {dto.id} не найдено.') from exc

    async def get_geographic_rule_parents(
        self,
        dto: GetGeographicRuleParentsRepoInput,
    ) -> GeographicRuleParentsRepoOutput:
        return self.geographic_rule_parents_dto
