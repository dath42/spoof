import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_nomenclature_parents.action import GetNomenclatureParentsAction
from src.api.web.tariffication.application.actions.get_nomenclature_parents.query import GetNomenclatureParentsQuery
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger


class TestGetNomenclatureParentsAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetNomenclatureParentsAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_read__proper_call_no_parents__return_empty(self):
        # act
        action_result = await self.action.read(query=GetNomenclatureParentsQuery())

        # assert
        assert not action_result.parents

    @pytest.mark.asyncio
    async def test_read__proper_call_only_top_level_exists__return_expected(
        self, nomenclatures_parent_repo_dto_factory
    ):
        # arrange
        parent_1 = nomenclatures_parent_repo_dto_factory(name='Топ Папка 1', children=[])
        parent_2 = nomenclatures_parent_repo_dto_factory(name='Топ Папка 2', children=[])

        self.repo.nomenclature_parents.extend([parent_1, parent_2])

        # act
        action_result = await self.action.read(query=GetNomenclatureParentsQuery())
        id_to_top_parent = {parent.id: parent for parent in action_result.parents}

        # assert
        assert len(action_result.parents) == 2
        assert set(id_to_top_parent.keys()) == {parent_1.id, parent_2.id}

        res_parent_1 = id_to_top_parent[parent_1.id]
        assert not res_parent_1.children

        res_parent_2 = id_to_top_parent[parent_2.id]
        assert not res_parent_2.children

    @pytest.mark.asyncio
    async def test_read__proper_call_three_levels_exist__return_expected(self, nomenclatures_parent_repo_dto_factory):
        # arrange
        child_2 = nomenclatures_parent_repo_dto_factory(name='Дочерняя Папка 2', children=[])
        child_1 = nomenclatures_parent_repo_dto_factory(name='Дочерняя Папка 1', children=[child_2])
        parent_1 = nomenclatures_parent_repo_dto_factory(name='Топ Папка 1', children=[child_1])

        self.repo.nomenclature_parents.extend([parent_1])

        # act
        action_result = await self.action.read(query=GetNomenclatureParentsQuery())
        id_to_top_parent = {parent.id: parent for parent in action_result.parents}

        # assert
        assert len(action_result.parents) == 1
        assert set(id_to_top_parent.keys()) == {parent_1.id}

        res_parent_1 = id_to_top_parent[parent_1.id]
        assert len(res_parent_1.children) == 1
        assert res_parent_1.children[0].id == child_1.id

        res_parent_1_child_1 = res_parent_1.children[0]
        assert len(res_parent_1_child_1.children) == 1
        assert res_parent_1_child_1.children[0].id == child_2.id

        res_parent_1_child_1_child_1 = res_parent_1_child_1.children[0]
        assert not res_parent_1_child_1_child_1.children
