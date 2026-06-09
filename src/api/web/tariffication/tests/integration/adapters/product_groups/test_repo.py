from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import sqlalchemy as sa

from src.api.web.tariffication.adapters.repositories.product_groups import ProductGroupsForReadAlchemyRepo
from src.api.web.tariffication.application.actions.get_product_groups.sorting_enum import ProductGroupsSortingEnum
from src.api.web.tariffication.application.repo_dto.product_groups import (
    GetProductGroupParentsRepoInput,
    GetProductGroupRepoInput,
)
from src.config import settings
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.application.exceptions import NestingDepthError
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.reference_books import ProductGroup, ProductGroupParent


if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from src.api.web.tariffication.application.repo_dto.product_groups import (
        ProductGroupParentsRepoOutput,
        ProductGroupRepoOutput,
        ProductGroupsRepoOutput,
    )
    from src.tariffication.adapters.db.models.reference_books import Nomenclature, ProductGroupParent


class TestProductGroupsForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = ProductGroupsForReadAlchemyRepo(session_manager=AsyncAlchemySessionManager())

    @pytest.mark.asyncio
    async def test_get_product_group_by_id__proper_call__proper_dto_returned(
        self,
        create_product_group_parent,
        create_nomenclature,
        create_product_group,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        nomenclature_1: Nomenclature = await create_nomenclature(name='Номенклатура 1', ekn='11111')
        nomenclature_2: Nomenclature = await create_nomenclature(name='Номенклатура 2', ekn='22222')
        product_group: ProductGroup = await create_product_group(
            parent=parent,
            nomenclatures=[nomenclature_1, nomenclature_2],
            is_all_products_required=True,
            is_archived=False,
        )
        dto = GetProductGroupRepoInput(id=product_group.id)
        id_to_nomenclature = {nomenclature.id: nomenclature for nomenclature in (nomenclature_1, nomenclature_2)}

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupRepoOutput = await self.repo.get_product_group_by_id(dto=dto)

        # assert
        assert result_dto.id == product_group.id
        assert result_dto.name == product_group.name
        assert result_dto.code == str(product_group.id)
        assert result_dto.is_all_products_in_group_required is product_group.is_all_products_required
        assert result_dto.is_archived is product_group.is_archived
        assert result_dto.parent is not None
        assert result_dto.parent.id == parent.id
        assert result_dto.parent.name == parent.name
        assert len(result_dto.nomenclatures) == 2
        for nomenclature_dto in result_dto.nomenclatures:
            expected_nomenclature = id_to_nomenclature[nomenclature_dto.id]
            assert nomenclature_dto.name == expected_nomenclature.name

    @pytest.mark.asyncio
    async def test_get_product_group_by_id__record_not_found__exception_raised(
        self,
        db_session_in_active_transaction: AsyncSession,
        assert_num_queries,
    ):
        # arrange
        await db_session_in_active_transaction.execute(sa.delete(ProductGroup))
        wrong_id = 1

        # act
        async with assert_num_queries(1):
            with pytest.raises(NotFoundException) as exc:
                await self.repo.get_product_group_by_id(dto=GetProductGroupRepoInput(id=wrong_id))

        # assert
        assert exc.value.code is None
        assert str(exc.value) == f'Группа товаров id: {wrong_id} не найдена.'

    @pytest.mark.asyncio
    async def test_get_product_groups__proper_call__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        product_group_01: ProductGroup = await create_product_group(name='Группа 1', parent=parent, is_archived=True)
        product_group_02: ProductGroup = await create_product_group(name='Группа 2', parent=parent, is_archived=False)
        product_group_03: ProductGroup = await create_product_group(name='Группа 3', parent=parent, is_archived=False)

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(parent_id=parent.id, sort_fields=(ProductGroupsSortingEnum.CODE,)),
            )

        # assert
        assert result_dto.total_count == 3
        assert len(result_dto.product_groups) == 3
        assert result_dto.product_groups[0].id == product_group_01.id
        assert result_dto.product_groups[0].name == product_group_01.name
        assert result_dto.product_groups[0].is_archived == product_group_01.is_archived
        assert result_dto.product_groups[1].id == product_group_02.id
        assert result_dto.product_groups[1].name == product_group_02.name
        assert result_dto.product_groups[1].is_archived == product_group_02.is_archived
        assert result_dto.product_groups[2].id == product_group_03.id
        assert result_dto.product_groups[2].name == product_group_03.name
        assert result_dto.product_groups[2].is_archived == product_group_03.is_archived

    @pytest.mark.asyncio
    async def test_get_product_groups__group_without_parent__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        product_group_without_parent: ProductGroup = await create_product_group(name='Группа без родителя', parent=None)
        await create_product_group(name='Группа с родителем', parent=parent)

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(parent_id=None, sort_fields=(ProductGroupsSortingEnum.CODE,)),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.product_groups) == 1
        assert result_dto.product_groups[0].id == product_group_without_parent.id
        assert result_dto.product_groups[0].name == product_group_without_parent.name

    @pytest.mark.asyncio
    async def test_get_product_groups__nothing_found__returned_empty(
        self,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(get_product_groups_repo_input())

        # assert
        assert result_dto.total_count == 0
        assert not result_dto.product_groups

    @pytest.mark.asyncio
    async def test_get_product_groups__filter_by_name__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        matched_product_group: ProductGroup = await create_product_group(name='Московская группа', parent=parent)
        await create_product_group(name='Ленинградская группа', parent=parent)

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(parent_id=parent.id, search_str='осКоВ'),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.product_groups) == 1
        assert result_dto.product_groups[0].id == matched_product_group.id

    @pytest.mark.asyncio
    async def test_get_product_groups__filter_by_parent_id__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent(name='Родитель')
        other_parent: ProductGroupParent = await create_product_group_parent(name='Другой родитель')
        product_group_01: ProductGroup = await create_product_group(name='Дочерняя_01', parent=parent)
        product_group_02: ProductGroup = await create_product_group(name='Дочерняя_02', parent=parent)
        await create_product_group(name='Чужая группа', parent=other_parent)

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(
                    parent_id=parent.id,
                    sort_fields=(ProductGroupsSortingEnum.NAME,),
                ),
            )

        # assert
        assert result_dto.total_count == 2
        assert len(result_dto.product_groups) == 2
        assert result_dto.product_groups[0].id == product_group_01.id
        assert result_dto.product_groups[1].id == product_group_02.id

    @pytest.mark.asyncio
    async def test_get_product_groups__filter_both_by_name_and_parent_id__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent(name='Родитель')
        matched_product_group: ProductGroup = await create_product_group(
            name='Дочерняя Москва',
            parent=parent,
        )
        await create_product_group(
            name='Дочерняя Петербург',
            parent=parent,
        )

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(
                    parent_id=parent.id,
                    search_str='моск',
                ),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.product_groups) == 1
        assert result_dto.product_groups[0].id == matched_product_group.id

    @pytest.mark.asyncio
    async def test_get_product_groups__filter_by_is_archived__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        archived_product_group: ProductGroup = await create_product_group(
            name='Архивная группа',
            parent=parent,
            is_archived=True,
        )
        await create_product_group(name='Активная группа', parent=parent, is_archived=False)

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(parent_id=parent.id, is_archived=True),
            )

        # assert
        assert result_dto.total_count == 1
        assert len(result_dto.product_groups) == 1
        assert result_dto.product_groups[0].id == archived_product_group.id
        assert result_dto.product_groups[0].is_archived is True

    @pytest.mark.asyncio
    async def test_get_product_groups__sort_by_name_desc__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        await create_product_group(name='Группа А', parent=parent)
        await create_product_group(name='Группа Я', parent=parent)

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(parent_id=parent.id, sort_fields=(ProductGroupsSortingEnum.NAME_DESC,)),
            )

        # assert
        assert result_dto.total_count == 2
        assert len(result_dto.product_groups) == 2
        assert result_dto.product_groups[0].name == 'Группа Я'
        assert result_dto.product_groups[1].name == 'Группа А'

    @pytest.mark.asyncio
    async def test_get_product_groups__sort_by_code_desc__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        first_product_group = await create_product_group(name='Первая', parent=parent)
        second_product_group = await create_product_group(name='Вторая', parent=parent)

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(parent_id=parent.id, sort_fields=(ProductGroupsSortingEnum.CODE_DESC,)),
            )

        # assert
        assert result_dto.total_count == 2
        assert len(result_dto.product_groups) == 2
        assert result_dto.product_groups[0].id == second_product_group.id
        assert result_dto.product_groups[1].id == first_product_group.id

    @pytest.mark.asyncio
    async def test_get_product_groups__pagination__returned_expected(
        self,
        create_product_group_parent,
        create_product_group,
        get_product_groups_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent: ProductGroupParent = await create_product_group_parent()
        await create_product_group(name='Группа А', parent=parent)
        await create_product_group(name='Группа Б', parent=parent)
        await create_product_group(name='Группа В', parent=parent)

        # act
        async with assert_num_queries(2):
            result_dto: ProductGroupsRepoOutput = await self.repo.get_product_groups(
                get_product_groups_repo_input(
                    parent_id=parent.id,
                    page=2,
                    size=2,
                    sort_fields=(ProductGroupsSortingEnum.NAME,),
                ),
            )

        # assert
        assert result_dto.total_count == 3
        assert len(result_dto.product_groups) == 1
        assert result_dto.product_groups[0].name == 'Группа В'

    @pytest.mark.asyncio
    async def test_get_product_group_parents__proper_call__proper_nested_structure_returned(
        self,
        create_product_group_parent,
        assert_num_queries,
    ):
        # arrange
        parent_0_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_0_01',
            nested_depth=0,
            parent=None,
        )
        parent_0_02: ProductGroupParent = await create_product_group_parent(
            name='Папка_0_02',
            nested_depth=0,
            parent=None,
        )
        parent_1_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_1_01',
            nested_depth=1,
            parent=parent_0_01,
        )
        parent_1_02: ProductGroupParent = await create_product_group_parent(
            name='Папка_1_02',
            nested_depth=1,
            parent=parent_0_01,
        )
        parent_2_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_2_01',
            nested_depth=2,
            parent=parent_1_01,
        )
        parent_2_02: ProductGroupParent = await create_product_group_parent(
            name='Папка_2_02',
            nested_depth=2,
            parent=parent_1_02,
        )
        parent_3_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_3_01',
            nested_depth=3,
            parent=parent_2_02,
        )
        parent_3_02: ProductGroupParent = await create_product_group_parent(
            name='Папка_3_02',
            nested_depth=3,
            parent=parent_2_02,
        )
        parent_3_03: ProductGroupParent = await create_product_group_parent(
            name='Папка_3_03',
            nested_depth=3,
            parent=parent_2_02,
        )

        # act
        async with assert_num_queries(1):
            result_dto: ProductGroupParentsRepoOutput = await self.repo.get_product_group_parents(
                dto=GetProductGroupParentsRepoInput(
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

        product_group_child_level_1_01_dto = result_dto.parents[0].children[0]
        assert product_group_child_level_1_01_dto.id == parent_1_01.id
        assert product_group_child_level_1_01_dto.name == parent_1_01.name
        assert len(product_group_child_level_1_01_dto.children) == 1

        product_group_child_level_1_02_dto = result_dto.parents[0].children[1]
        assert product_group_child_level_1_02_dto.id == parent_1_02.id
        assert product_group_child_level_1_02_dto.name == parent_1_02.name
        assert len(product_group_child_level_1_02_dto.children) == 1

        product_group_child_level_2_01_dto = product_group_child_level_1_01_dto.children[0]
        assert product_group_child_level_2_01_dto.id == parent_2_01.id
        assert product_group_child_level_2_01_dto.name == parent_2_01.name
        assert not product_group_child_level_2_01_dto.children

        product_group_child_level_2_02_dto = product_group_child_level_1_02_dto.children[0]
        assert product_group_child_level_2_02_dto.id == parent_2_02.id
        assert product_group_child_level_2_02_dto.name == parent_2_02.name
        assert len(product_group_child_level_2_02_dto.children) == 3

        product_group_child_level_3_01_dto = product_group_child_level_2_02_dto.children[0]
        assert product_group_child_level_3_01_dto.id == parent_3_01.id
        assert product_group_child_level_3_01_dto.name == parent_3_01.name
        assert not product_group_child_level_3_01_dto.children

        product_group_child_level_3_02_dto = product_group_child_level_2_02_dto.children[1]
        assert product_group_child_level_3_02_dto.id == parent_3_02.id
        assert product_group_child_level_3_02_dto.name == parent_3_02.name
        assert not product_group_child_level_3_02_dto.children

        product_group_child_level_3_03_dto = product_group_child_level_2_02_dto.children[2]
        assert product_group_child_level_3_03_dto.id == parent_3_03.id
        assert product_group_child_level_3_03_dto.name == parent_3_03.name
        assert not product_group_child_level_3_03_dto.children

    @pytest.mark.asyncio
    async def test_get_product_group_parents__too_deep_nesting__exception_raised(
        self,
        create_product_group_parent,
        assert_num_queries,
    ):
        # arrange
        parent_0_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_0_01',
            nested_depth=0,
            parent=None,
        )
        parent_1_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_1_01',
            nested_depth=1,
            parent=parent_0_01,
        )
        parent_2_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_2_01',
            nested_depth=2,
            parent=parent_1_01,
        )
        parent_3_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_3_01',
            nested_depth=3,
            parent=parent_2_01,
        )
        parent_4_01: ProductGroupParent = await create_product_group_parent(
            name='Папка_4_01',
            nested_depth=4,
            parent=parent_3_01,
        )

        # act
        async with assert_num_queries(1):
            with pytest.raises(NestingDepthError) as exc:
                await self.repo.get_product_group_parents(
                    dto=GetProductGroupParentsRepoInput(
                        max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
                    ),
                )

        # assert
        assert exc.value.code is None
        assert str(exc.value) == (
            f'Превышена максимальная глубина вложенности папок групп товаров: parent_id={parent_4_01.id}'
        )
