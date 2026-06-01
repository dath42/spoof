from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import sqlalchemy as sa

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.application.repo_dto.geographic_rules import GetGeographicRuleRepoInput
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.extra_services_rates import GeographicRule


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from src.api.web.tariffication.application.repo_dto.geographic_rules import GeographicRuleRepoOutput
    from src.tariffication.adapters.db.models.extra_services_rates import GeographicRuleParent
    from src.tariffication.adapters.db.models.reference_books import Region


class TestGeographicRulesForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_get_geographic_rule_by_id__proper_call__proper_dto_returned(
        self,
        create_region,
        create_geographic_rule_parent,
        create_geographic_rule,
        assert_num_queries,
    ):
        # arrange
        region: Region = await create_region()
        parent: GeographicRuleParent = await create_geographic_rule_parent()
        geographic_rule: GeographicRule = await create_geographic_rule(region=region, parent=parent)
        expected_parsed_polygon = (
            ('39.88728552138921', '43.48970585633234'),
            ('39.98238592422051', '43.492455392335785'),
            ('40.00753431594475', '43.43350023759072'),
            ('40.015709689022295', '43.417501094006106'),
            ('40.00259905135711', '43.395489450527705'),
            ('39.88797216689702', '43.481206493530514'),
        )
        dto = GetGeographicRuleRepoInput(id=geographic_rule.id)

        # act
        async with assert_num_queries(1):
            result_dto: GeographicRuleRepoOutput = await self.repo.get_geographic_rule_by_id(dto=dto)

        # assert
        assert result_dto.id == geographic_rule.id
        assert result_dto.name == geographic_rule.name
        assert result_dto.priority == geographic_rule.priority
        assert result_dto.polygon == expected_parsed_polygon
        assert result_dto.is_archived is geographic_rule.is_archived
        assert result_dto.delivery_place.id == region.id
        assert result_dto.delivery_place.name == region.name
        assert result_dto.parent is not None
        assert result_dto.parent.id == parent.id
        assert result_dto.parent.name == parent.name

    @pytest.mark.asyncio
    async def test_get_geographic_rule_by_id__record_not_found__exception_raised(
        self,
        db_session_in_active_transaction: AsyncSession,
        assert_num_queries,
    ):
        # arrange
        await db_session_in_active_transaction.execute(sa.delete(GeographicRule))
        wrong_id = 1

        # act
        async with assert_num_queries(1):
            with pytest.raises(NotFoundException) as exc:
                await self.repo.get_geographic_rule_by_id(dto=GetGeographicRuleRepoInput(id=wrong_id))

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Географическое правило id: {wrong_id} не найдено.'

    @pytest.mark.asyncio
    async def test_get_geographic_rule_by_id__proper_call__polygon_string_parsed_correctly(
        self,
        create_region,
        create_geographic_rule,
        assert_num_queries,
    ):
        # arrange
        region: Region = await create_region()
        polygon_string = (
            ' [  39.88728552138921, 43.48970585633234], [39.98238592422051,     43.492455392335785] , '
            '[40.00753431594475,43.43350023759072],[40.015709689022295,43.417501094006106],'
            '  [40.00259905135711, 43.395489450527705]    ,[  39.94959860122287,43.406034768130354    ]'
        )
        geographic_rule: GeographicRule = await create_geographic_rule(region=region, polygon=polygon_string)
        expected_parsed_polygon = (
            ('39.88728552138921', '43.48970585633234'),
            ('39.98238592422051', '43.492455392335785'),
            ('40.00753431594475', '43.43350023759072'),
            ('40.015709689022295', '43.417501094006106'),
            ('40.00259905135711', '43.395489450527705'),
            ('39.94959860122287', '43.406034768130354'),
        )
        dto = GetGeographicRuleRepoInput(id=geographic_rule.id)

        # act
        async with assert_num_queries(1):
            result_dto: GeographicRuleRepoOutput = await self.repo.get_geographic_rule_by_id(dto=dto)

        # assert
        assert result_dto.polygon == expected_parsed_polygon
