from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import sqlalchemy as sa

from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.application.actions.get_cartographic_polygons.sorting_enum import (
    CartographicPolygonsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
    GetCartographicPolygonParentsRepoInput,
    GetCartographicPolygonRepoInput,
)
from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.application.exceptions import NestingDepthError
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.extra_services_rates import CartographicPolygon, CartographicPolygonParent


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
        CartographicPolygonParentsRepoOutput,
        CartographicPolygonRepoOutput,
        CartographicPolygonsRepoOutput,
    )
    from src.tariffication.adapters.db.models.reference_books import Region


class TestCartographicPolygonsForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_get_cartographic_polygon_by_id__proper_call__proper_dto_returned(
        self,
        create_region,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        assert_num_queries,
    ):
        # arrange
        region: Region = await create_region()
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent()
        cartographic_polygon: CartographicPolygon = await create_cartographic_polygon(region=region, parent=parent)
        expected_parsed_polygon = (
            ('39.88728552138921', '43.48970585633234'),
            ('39.98238592422051', '43.492455392335785'),
            ('40.00753431594475', '43.43350023759072'),
            ('40.015709689022295', '43.417501094006106'),
            ('40.00259905135711', '43.395489450527705'),
            ('39.88797216689702', '43.481206493530514'),
        )
        dto = GetCartographicPolygonRepoInput(id=cartographic_polygon.id)

        # act
        async with assert_num_queries(1):
            result_dto: CartographicPolygonRepoOutput = await self.repo.get_cartographic_polygon_by_id(dto=dto)

        # assert
        assert result_dto.id == cartographic_polygon.id
        assert result_dto.name == cartographic_polygon.name
        assert result_dto.priority == cartographic_polygon.priority
        assert result_dto.polygon == expected_parsed_polygon
        assert result_dto.is_archived is cartographic_polygon.is_archived
        assert result_dto.delivery_place.id == region.id
        assert result_dto.delivery_place.name == region.name
        assert result_dto.parent is not None
        assert result_dto.parent.id == parent.id
        assert result_dto.parent.name == parent.name

    @pytest.mark.asyncio
    async def test_get_cartographic_polygon_by_id__record_not_found__exception_raised(
        self,
        db_session_in_active_transaction: AsyncSession,
        assert_num_queries,
    ):
        # arrange
        await db_session_in_active_transaction.execute(sa.delete(CartographicPolygon))
        wrong_id = 1

        # act
        async with assert_num_queries(1):
            with pytest.raises(NotFoundException) as exc:
                await self.repo.get_cartographic_polygon_by_id(dto=GetCartographicPolygonRepoInput(id=wrong_id))

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Картографический полигон id: {wrong_id} не найден.'

    @pytest.mark.asyncio
    async def test_get_cartographic_polygon_by_id__proper_call__polygon_string_parsed_correctly(
        self,
        create_region,
        create_cartographic_polygon,
        assert_num_queries,
    ):
        # arrange
        region: Region = await create_region()
        polygon_string = (
            ' [  39.88728552138921, 43.48970585633234], [39.98238592422051,     43.492455392335785] , '
            '[40.00753431594475,43.43350023759072],[40.015709689022295,43.417501094006106],'
            '  [40.00259905135711, 43.395489450527705]    ,[  39.94959860122287,43.406034768130354    ]'
        )
        cartographic_polygon: CartographicPolygon = await create_cartographic_polygon(
            region=region, polygon=polygon_string
        )
        expected_parsed_polygon = (
            ('39.88728552138921', '43.48970585633234'),
            ('39.98238592422051', '43.492455392335785'),
            ('40.00753431594475', '43.43350023759072'),
            ('40.015709689022295', '43.417501094006106'),
            ('40.00259905135711', '43.395489450527705'),
            ('39.94959860122287', '43.406034768130354'),
        )
        dto = GetCartographicPolygonRepoInput(id=cartographic_polygon.id)

        # act
        async with assert_num_queries(1):
            result_dto: CartographicPolygonRepoOutput = await self.repo.get_cartographic_polygon_by_id(dto=dto)

        # assert
        assert result_dto.polygon == expected_parsed_polygon

    @pytest.mark.asyncio
    async def test_get_cartographic_polygon_parents__proper_call__proper_nested_structure_returned(
        self,
        db_session_in_active_transaction: AsyncSession,
        create_cartographic_polygon_parent,
        assert_num_queries,
    ):
        # arrange
        await db_session_in_active_transaction.execute(sa.delete(CartographicPolygonParent))

        parent_0_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_0_01',
            nested_depth=0,
            parent=None,
        )
        parent_0_02: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_0_02',
            nested_depth=0,
            parent=None,
        )
        parent_1_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_1_01',
            nested_depth=1,
            parent=parent_0_01,
        )
        parent_1_02: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_1_02',
            nested_depth=1,
            parent=parent_0_01,
        )
        parent_2_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_2_01',
            nested_depth=2,
            parent=parent_1_01,
        )
        parent_2_02: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_2_02',
            nested_depth=2,
            parent=parent_1_02,
        )
        parent_3_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_3_01',
            nested_depth=3,
            parent=parent_2_02,
        )
        parent_3_02: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_3_02',
            nested_depth=3,
            parent=parent_2_02,
        )
        parent_3_03: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_3_03',
            nested_depth=3,
            parent=parent_2_02,
        )

        # act
        async with assert_num_queries(1):
            result_dto: CartographicPolygonParentsRepoOutput = await self.repo.get_cartographic_polygon_parents(
                dto=GetCartographicPolygonParentsRepoInput(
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
    async def test_get_cartographic_polygon_parents__too_deep_nesting__exception_raised(
        self,
        db_session_in_active_transaction: AsyncSession,
        create_cartographic_polygon_parent,
        assert_num_queries,
    ):
        # arrange
        await db_session_in_active_transaction.execute(sa.delete(CartographicPolygonParent))

        parent_0_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_0_01',
            nested_depth=0,
            parent=None,
        )
        parent_1_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_1_01',
            nested_depth=0,
            parent=parent_0_01,
        )
        parent_2_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_2_01',
            nested_depth=1,
            parent=parent_1_01,
        )
        parent_3_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_3_01',
            nested_depth=1,
            parent=parent_2_01,
        )
        parent_4_01: CartographicPolygonParent = await create_cartographic_polygon_parent(
            name='Папка_4_01',
            nested_depth=2,
            parent=parent_3_01,
        )

        # act
        async with assert_num_queries(1):
            with pytest.raises(NestingDepthError) as exc:
                await self.repo.get_cartographic_polygon_parents(
                    dto=GetCartographicPolygonParentsRepoInput(
                        max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
                    ),
                )

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Превышена максимальная глубина вложенности папок: parent_id={parent_4_01.id}.'

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__proper_call__returned_expected(
        self,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent()
        cartographic_polygon_01: CartographicPolygon = await create_cartographic_polygon(
            name='Полигон 1',
            parent=parent,
            is_archived=True,
        )
        cartographic_polygon_02: CartographicPolygon = await create_cartographic_polygon(
            name='Полигон 2',
            parent=parent,
            is_archived=False,
        )
        cartographic_polygon_03: CartographicPolygon = await create_cartographic_polygon(
            name='Полигон 3',
            parent=parent,
            is_archived=False,
        )

        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(sort_fields=(CartographicPolygonsSortingEnum.CODE,)),
            )

        # assert
        assert result_dto.total_count == 3
        assert len(result_dto.cartographic_polygons) == 3
        assert result_dto.cartographic_polygons[0].id == cartographic_polygon_01.id
        assert result_dto.cartographic_polygons[0].name == cartographic_polygon_01.name
        assert result_dto.cartographic_polygons[0].priority == cartographic_polygon_01.priority
        assert result_dto.cartographic_polygons[0].is_archived == cartographic_polygon_01.is_archived
        assert result_dto.cartographic_polygons[0].delivery_place.id == cartographic_polygon_01.region_id
        assert result_dto.cartographic_polygons[0].delivery_place.name == cartographic_polygon_01.region.name
        assert result_dto.cartographic_polygons[1].id == cartographic_polygon_02.id
        assert result_dto.cartographic_polygons[2].id == cartographic_polygon_03.id

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__nothing_found__returned_empty(
        self,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(),
            )

        # assert
        assert result_dto.total_count == 0
        assert not result_dto.cartographic_polygons

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__filter_by_name__returned_expected(
        self,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent()
        matched_cartographic_polygon: CartographicPolygon = await create_cartographic_polygon(
            name='Московский полигон',
            parent=parent,
        )
        await create_cartographic_polygon(name='Ленинградский полигон', parent=parent)

        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(parent_id=parent.id, search_str='осКоВ'),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.cartographic_polygons) == 1
        assert result_dto.cartographic_polygons[0].id == matched_cartographic_polygon.id

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__filter_by_region_name__returned_expected(
        self,
        create_region,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent()
        matched_region: Region = await create_region(name='Московский регион')
        other_region: Region = await create_region(name='Ленинградский регион')
        matched_cartographic_polygon: CartographicPolygon = await create_cartographic_polygon(
            name='Полигон 1',
            parent=parent,
            region=matched_region,
        )
        await create_cartographic_polygon(name='Полигон 2', parent=parent, region=other_region)

        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(parent_id=parent.id, search_str='осКоВ'),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.cartographic_polygons) == 1
        assert result_dto.cartographic_polygons[0].id == matched_cartographic_polygon.id

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__filter_by_parent_id__returned_expected(
        self,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent(name='Родитель')
        other_parent: CartographicPolygonParent = await create_cartographic_polygon_parent(name='Другой родитель')
        cartographic_polygon_01: CartographicPolygon = await create_cartographic_polygon(
            name='Дочерний_01',
            parent=parent,
        )
        cartographic_polygon_02: CartographicPolygon = await create_cartographic_polygon(
            name='Дочерний_02',
            parent=parent,
        )
        await create_cartographic_polygon(name='Чужой полигон', parent=other_parent)

        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(
                    parent_id=parent.id,
                    sort_fields=(CartographicPolygonsSortingEnum.NAME,),
                ),
            )

        # assert
        assert result_dto.total_count == 2
        assert len(result_dto.cartographic_polygons) == 2
        assert result_dto.cartographic_polygons[0].id == cartographic_polygon_01.id
        assert result_dto.cartographic_polygons[1].id == cartographic_polygon_02.id

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__filter_by_region_id__returned_expected(
        self,
        create_region,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent()
        matched_region: Region = await create_region(name='Регион 1')
        other_region: Region = await create_region(name='Регион 2')
        matched_cartographic_polygon: CartographicPolygon = await create_cartographic_polygon(
            name='Полигон 1',
            parent=parent,
            region=matched_region,
        )
        await create_cartographic_polygon(name='Полигон 2', parent=parent, region=other_region)

        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(region_id=matched_region.id),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.cartographic_polygons) == 1
        assert result_dto.cartographic_polygons[0].id == matched_cartographic_polygon.id

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__filter_by_is_archived__returned_expected(
        self,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent()
        archived_cartographic_polygon: CartographicPolygon = await create_cartographic_polygon(
            name='Архивный полигон',
            parent=parent,
            is_archived=True,
        )
        await create_cartographic_polygon(name='Активный полигон', parent=parent, is_archived=False)

        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(parent_id=parent.id, is_archived=True),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.cartographic_polygons) == 1
        assert result_dto.cartographic_polygons[0].id == archived_cartographic_polygon.id
        assert result_dto.cartographic_polygons[0].is_archived is True

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__sort_by_name_desc__returned_expected(
        self,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent()
        await create_cartographic_polygon(name='Полигон А', parent=parent)
        await create_cartographic_polygon(name='Полигон Я', parent=parent)

        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(
                    parent_id=parent.id,
                    sort_fields=(CartographicPolygonsSortingEnum.NAME_DESC,),
                ),
            )

        # assert
        assert result_dto.total_count == 2
        assert len(result_dto.cartographic_polygons) == 2
        assert result_dto.cartographic_polygons[0].name == 'Полигон Я'
        assert result_dto.cartographic_polygons[1].name == 'Полигон А'

    @pytest.mark.asyncio
    async def test_get_cartographic_polygons__pagination__returned_expected(
        self,
        create_cartographic_polygon_parent,
        create_cartographic_polygon,
        get_cartographic_polygons_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: CartographicPolygonParent = await create_cartographic_polygon_parent()
        await create_cartographic_polygon(name='Полигон А', parent=parent)
        await create_cartographic_polygon(name='Полигон Б', parent=parent)
        await create_cartographic_polygon(name='Полигон В', parent=parent)

        # act
        async with assert_num_queries(2):
            result_dto: CartographicPolygonsRepoOutput = await self.repo.get_cartographic_polygons(
                get_cartographic_polygons_repo_input(
                    parent_id=parent.id,
                    page=2,
                    size=2,
                    sort_fields=(CartographicPolygonsSortingEnum.NAME,),
                ),
            )

        # assert
        assert result_dto.total_count == 3
        assert len(result_dto.cartographic_polygons) == 1
        assert result_dto.cartographic_polygons[0].name == 'Полигон В'
