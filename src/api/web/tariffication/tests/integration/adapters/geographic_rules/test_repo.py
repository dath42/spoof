from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import sqlalchemy as sa

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.application.repo_dto.geographic_rules import (
    GetGeographicRuleParentsRepoInput,
    GetGeographicRuleRepoInput,
)
from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.application.exceptions import NestingDepthError
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.extra_services_rates import GeographicRule, GeographicRuleParent


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from src.api.web.tariffication.application.repo_dto.geographic_rules import (
        GeographicRuleParentsRepoOutput,
        GeographicRuleRepoOutput,
    )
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

    @pytest.mark.asyncio
    async def test_get_geographic_rule_parents__proper_call__proper_nested_structure_returned(
        self,
        db_session_in_active_transaction: AsyncSession,
        create_geographic_rule_parent,
        assert_num_queries,
    ):
        # arrange
        await db_session_in_active_transaction.execute(sa.delete(GeographicRuleParent))

        parent_0_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_0_01',
            nested_depth=0,
            parent=None,
        )
        parent_0_02: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_0_02',
            nested_depth=0,
            parent=None,
        )
        parent_1_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_1_01',
            nested_depth=1,
            parent=parent_0_01,
        )
        parent_1_02: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_1_02',
            nested_depth=1,
            parent=parent_0_01,
        )
        parent_2_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_2_01',
            nested_depth=2,
            parent=parent_1_01,
        )
        parent_2_02: Region = await create_geographic_rule_parent(
            name='Папка_2_02',
            nested_depth=2,
            parent=parent_1_02,
        )
        parent_3_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_3_01',
            nested_depth=3,
            parent=parent_2_02,
        )
        parent_3_02: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_3_02',
            nested_depth=3,
            parent=parent_2_02,
        )
        parent_3_03: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_3_03',
            nested_depth=3,
            parent=parent_2_02,
        )

        # act
        async with assert_num_queries(1):
            result_dto: GeographicRuleParentsRepoOutput = await self.repo.get_geographic_rule_parents(
                dto=GetGeographicRuleParentsRepoInput(
                    max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
                ),
            )

        # assert
        assert len(result_dto.parents) == 2

        assert result_dto.parents[0].id == parent_0_01.id
        assert result_dto.parents[0].name == parent_0_01.name
        assert len(result_dto.parents[0].children) == 2

        assert result_dto.parents[1].id == parent_0_02.id
        assert result_dto.parents[1].name == parent_0_02.name
        assert not result_dto.parents[1].children

        region_child_level_1_01_dto = result_dto.parents[0].children[0]
        assert region_child_level_1_01_dto.id == parent_1_01.id
        assert region_child_level_1_01_dto.name == parent_1_01.name
        assert len(region_child_level_1_01_dto.children) == 1

        region_child_level_1_02_dto = result_dto.parents[0].children[1]
        assert region_child_level_1_02_dto.id == parent_1_02.id
        assert region_child_level_1_02_dto.name == parent_1_02.name
        assert len(region_child_level_1_02_dto.children) == 1

        region_child_level_2_01_dto = region_child_level_1_01_dto.children[0]
        assert region_child_level_2_01_dto.id == parent_2_01.id
        assert region_child_level_2_01_dto.name == parent_2_01.name
        assert not region_child_level_2_01_dto.children

        region_child_level_2_02_dto = region_child_level_1_02_dto.children[0]
        assert region_child_level_2_02_dto.id == parent_2_02.id
        assert region_child_level_2_02_dto.name == parent_2_02.name
        assert len(region_child_level_2_02_dto.children) == 3

        region_child_level_3_01_dto = region_child_level_2_02_dto.children[0]
        assert region_child_level_3_01_dto.id == parent_3_01.id
        assert region_child_level_3_01_dto.name == parent_3_01.name
        assert not region_child_level_3_01_dto.children

        region_child_level_3_02_dto = region_child_level_2_02_dto.children[1]
        assert region_child_level_3_02_dto.id == parent_3_02.id
        assert region_child_level_3_02_dto.name == parent_3_02.name
        assert not region_child_level_3_02_dto.children

        region_child_level_3_03_dto = region_child_level_2_02_dto.children[2]
        assert region_child_level_3_03_dto.id == parent_3_03.id
        assert region_child_level_3_03_dto.name == parent_3_03.name
        assert not region_child_level_3_03_dto.children

    @pytest.mark.asyncio
    async def test_get_geographic_rule_parents__too_deep_nesting__exception_raised(
        self,
        db_session_in_active_transaction: AsyncSession,
        create_geographic_rule_parent,
        assert_num_queries,
    ):
        # arrange
        await db_session_in_active_transaction.execute(sa.delete(GeographicRuleParent))

        parent_0_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_0_01',
            nested_depth=0,
            parent=None,
        )
        parent_1_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_1_01',
            nested_depth=0,
            parent=parent_0_01,
        )
        parent_2_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_2_01',
            nested_depth=1,
            parent=parent_1_01,
        )
        parent_3_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_3_01',
            nested_depth=1,
            parent=parent_2_01,
        )
        parent_4_01: GeographicRuleParent = await create_geographic_rule_parent(
            name='Папка_4_01',
            nested_depth=2,
            parent=parent_3_01,
        )

        # act
        async with assert_num_queries(1):
            with pytest.raises(NestingDepthError) as exc:
                await self.repo.get_geographic_rule_parents(
                    dto=GetGeographicRuleParentsRepoInput(
                        max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
                    ),
                )

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Превышена максимальная глубина вложенности папок: parent_id={parent_4_01.id}.'
