import pytest

from src.api.web.tariffication.adapters.repositories.nomenclatures import NomenclaturesForReadAlchemyRepo
from src.api.web.tariffication.application.actions.get_nomenclatures.query import NomenclatureSortingEnum
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager


class TestNomenclaturesForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = NomenclaturesForReadAlchemyRepo(
            session_manager=AsyncAlchemySessionManager(),
        )

    @pytest.mark.asyncio
    async def test_get_nomenclature_parents__proper_call_no_parents__return_empty(
        self,
        db_session,
        assert_num_queries,
    ):
        # act
        async with assert_num_queries(1):
            repo_result = await self.repo.get_nomenclature_parents()

        # assert
        assert not repo_result.parents

    @pytest.mark.asyncio
    async def test_get_nomenclature_parents__proper_call_only_top_level_exist__return_expected(
        self,
        db_session,
        create_nomenclature_parent,
        assert_num_queries,
    ):
        # arrange
        top_parent_1 = await create_nomenclature_parent(name='Топ Папка 1', nested_depth=1, parent_id=None)
        top_parent_2 = await create_nomenclature_parent(name='Топ Папка 2', nested_depth=1, parent_id=None)

        # act
        async with assert_num_queries(1):
            repo_result = await self.repo.get_nomenclature_parents()
        id_to_top_parent = {parent.id: parent for parent in repo_result.parents}

        # assert
        assert len(repo_result.parents) == 2
        assert set(id_to_top_parent.keys()) == {top_parent_1.id, top_parent_2.id}

        res_parent_1 = id_to_top_parent[top_parent_1.id]
        assert not res_parent_1.children

        res_parent_2 = id_to_top_parent[top_parent_2.id]
        assert not res_parent_2.children

    @pytest.mark.asyncio
    async def test_get_nomenclature_parents__proper_call_three_levels_exist__return_expected(
        self,
        db_session,
        create_nomenclature_parent,
        assert_num_queries,
    ):
        # arrange
        top_parent_1 = await create_nomenclature_parent(name='Топ Папка 1', nested_depth=1, parent_id=None)
        top_parent_2 = await create_nomenclature_parent(name='Топ Папка 2', nested_depth=1, parent_id=None)
        child_1 = await create_nomenclature_parent(
            name='Дочерняя Папка 1',
            nested_depth=2,
            parent_id=top_parent_1.id,
        )
        child_2 = await create_nomenclature_parent(
            name='Дочерняя Папка 2',
            nested_depth=3,
            parent_id=child_1.id,
        )

        # act
        async with assert_num_queries(1):
            repo_result = await self.repo.get_nomenclature_parents()
        id_to_top_parent = {parent.id: parent for parent in repo_result.parents}

        # assert
        assert len(repo_result.parents) == 2
        assert set(id_to_top_parent.keys()) == {top_parent_1.id, top_parent_2.id}

        res_parent_1 = id_to_top_parent[top_parent_1.id]
        assert len(res_parent_1.children) == 1

        res_child_1 = res_parent_1.children[0]
        assert res_child_1.id == child_1.id
        assert len(res_child_1.children) == 1

        res_child_2 = res_child_1.children[0]
        assert res_child_2.id == child_2.id
        assert not res_child_2.children

        res_parent_2 = id_to_top_parent[top_parent_2.id]
        assert not res_parent_2.children

    @pytest.mark.asyncio
    async def test_get_nomenclatures__proper_call_no_nomenclatures__return_empty(
        self,
        db_session,
        create_nomenclature_parent,
        get_nomenclatures_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent = await create_nomenclature_parent(name='Папка', nested_depth=1, parent_id=None)
        repo_input = get_nomenclatures_repo_input(parent_id=parent.id)

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_nomenclatures(input=repo_input)

        # assert
        assert not repo_result.nomenclatures
        assert repo_result.total_count == 0

    @pytest.mark.asyncio
    async def test_get_nomenclatures__proper_call_nomenclatures_exist__return_expected(
        self,
        db_session,
        create_nomenclature_parent,
        create_nomenclature,
        get_nomenclatures_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent = await create_nomenclature_parent(name='Папка', nested_depth=1, parent_id=None)
        other_parent = await create_nomenclature_parent(name='Другая папка', nested_depth=1, parent_id=None)
        nomenclature_1 = await create_nomenclature(name='Номенклатура 1', parent_id=parent.id)
        nomenclature_2 = await create_nomenclature(name='Номенклатура 2', parent_id=parent.id)
        await create_nomenclature(name='Чужая номенклатура', parent_id=other_parent.id)

        repo_input = get_nomenclatures_repo_input(
            parent_id=parent.id,
            sort_fields=[NomenclatureSortingEnum.ID_ASC],
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_nomenclatures(input=repo_input)

        # assert
        assert len(repo_result.nomenclatures) == 2
        assert repo_result.total_count == 2

        assert repo_result.nomenclatures[0].id == nomenclature_1.id
        assert repo_result.nomenclatures[0].name == nomenclature_1.name
        assert repo_result.nomenclatures[0].code == str(nomenclature_1.id)
        assert repo_result.nomenclatures[1].id == nomenclature_2.id
        assert repo_result.nomenclatures[1].name == nomenclature_2.name
        assert repo_result.nomenclatures[1].code == str(nomenclature_2.id)

    @pytest.mark.asyncio
    async def test_get_nomenclatures__proper_call_nomenclatures_exist_without_parent__return_expected(
        self,
        db_session,
        create_nomenclature_parent,
        create_nomenclature,
        get_nomenclatures_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent = await create_nomenclature_parent(name='Папка', nested_depth=1, parent_id=None)
        nomenclature_1 = await create_nomenclature(name='Номенклатура 1', parent_id=None)
        nomenclature_2 = await create_nomenclature(name='Номенклатура 2', parent_id=None)
        await create_nomenclature(name='Чужая номенклатура', parent_id=parent.id)

        repo_input = get_nomenclatures_repo_input(
            parent_id=None,
            sort_fields=[NomenclatureSortingEnum.ID_ASC],
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_nomenclatures(input=repo_input)

        # assert
        assert len(repo_result.nomenclatures) == 2
        assert repo_result.total_count == 2

        assert repo_result.nomenclatures[0].id == nomenclature_1.id
        assert repo_result.nomenclatures[0].name == nomenclature_1.name
        assert repo_result.nomenclatures[0].code == str(nomenclature_1.id)
        assert repo_result.nomenclatures[1].id == nomenclature_2.id
        assert repo_result.nomenclatures[1].name == nomenclature_2.name
        assert repo_result.nomenclatures[1].code == str(nomenclature_2.id)

    @pytest.mark.asyncio
    async def test_get_nomenclatures__search_by_name__return_expected(
        self,
        db_session,
        create_nomenclature_parent,
        create_nomenclature,
        get_nomenclatures_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent = await create_nomenclature_parent(name='Папка', nested_depth=1, parent_id=None)
        matched = await create_nomenclature(name='Кирпич красный', parent_id=parent.id)
        await create_nomenclature(name='Блок бетонный', parent_id=parent.id)

        repo_input = get_nomenclatures_repo_input(
            parent_id=parent.id,
            search_str='крас',
            sort_fields=[NomenclatureSortingEnum.ID_ASC],
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_nomenclatures(input=repo_input)

        # assert
        assert len(repo_result.nomenclatures) == 1
        assert repo_result.total_count == 1

        assert repo_result.nomenclatures[0].id == matched.id
        assert repo_result.nomenclatures[0].name == matched.name

    @pytest.mark.parametrize(
        ('page', 'size', 'expected_names'),
        [
            (1, 2, ['Кирпич', 'Бетон']),
            (2, 2, ['Кровля']),
            (3, 2, []),
            (1, 10, ['Кирпич', 'Бетон', 'Кровля']),
        ],
    )
    @pytest.mark.asyncio
    async def test_get_nomenclatures__pagination__return_expected(
        self,
        db_session,
        create_nomenclature_parent,
        create_nomenclature,
        get_nomenclatures_repo_input,
        assert_num_queries,
        page: int,
        size: int,
        expected_names: list[str],
    ):
        # arrange
        parent = await create_nomenclature_parent(name='Папка', nested_depth=1, parent_id=None)
        await create_nomenclature(name='Кирпич', parent_id=parent.id)
        await create_nomenclature(name='Бетон', parent_id=parent.id)
        await create_nomenclature(name='Кровля', parent_id=parent.id)

        repo_input = get_nomenclatures_repo_input(
            parent_id=parent.id,
            page=page,
            size=size,
            sort_fields=[NomenclatureSortingEnum.ID_ASC],
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_nomenclatures(input=repo_input)

        # assert
        assert repo_result.total_count == 3
        assert [nomenclature.name for nomenclature in repo_result.nomenclatures] == expected_names

    @pytest.mark.parametrize(
        ('sort_fields', 'expected_names'),
        [
            ([NomenclatureSortingEnum.NAME_ASC], ['Бетон', 'Кирпич']),
            ([NomenclatureSortingEnum.NAME_DESC], ['Кирпич', 'Бетон']),
            ([NomenclatureSortingEnum.ID_ASC], ['Бетон', 'Кирпич']),
            ([NomenclatureSortingEnum.ID_DESC], ['Кирпич', 'Бетон']),
            ([NomenclatureSortingEnum.CODE_ASC], ['Бетон', 'Кирпич']),
            ([NomenclatureSortingEnum.CODE_DESC], ['Кирпич', 'Бетон']),
        ],
    )
    @pytest.mark.asyncio
    async def test_get_nomenclatures__sorting__return_expected(
        self,
        db_session,
        create_nomenclature_parent,
        create_nomenclature,
        get_nomenclatures_repo_input,
        assert_num_queries,
        sort_fields: list[NomenclatureSortingEnum],
        expected_names: list[str],
    ):
        # arrange
        parent = await create_nomenclature_parent(name='Папка', nested_depth=1, parent_id=None)
        await create_nomenclature(name='Бетон', parent_id=parent.id)
        await create_nomenclature(name='Кирпич', parent_id=parent.id)

        repo_input = get_nomenclatures_repo_input(
            parent_id=parent.id,
            sort_fields=sort_fields,
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_nomenclatures(input=repo_input)

        # assert
        assert repo_result.total_count == 2
        assert [nomenclature.name for nomenclature in repo_result.nomenclatures] == expected_names
