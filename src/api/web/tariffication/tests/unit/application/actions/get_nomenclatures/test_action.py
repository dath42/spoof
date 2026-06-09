import pytest

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.actions.get_nomenclatures.action import GetNomenclaturesAction
from src.api.web.tariffication.application.actions.get_nomenclatures.query import GetNomenclaturesQuery
from src.api.web.tariffication.application.actions.get_nomenclatures.result import GetNomenclaturesResult
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.pagination import PageSizePagination


class TestGetNomenclaturesAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = TarifficationForReadInMemoryRepo()
        self.action = GetNomenclaturesAction(
            repo=self.repo,
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
        )

    @pytest.mark.asyncio
    async def test_read__proper_call_no_nomenclatures__return_empty(self):
        # arrange
        query = GetNomenclaturesQuery(
            parent_id=1,
            search_str=None,
            pagination=PageSizePagination(page=1, size=10),
            sort_fields=None,
        )

        # act
        action_result: GetNomenclaturesResult = await self.action.read(query=query)

        # assert
        assert not action_result.nomenclatures
        assert action_result.total_count == 0

    @pytest.mark.asyncio
    async def test_read__proper_call__return_expected(
        self,
        nomenclature_repo_dto_factory,
    ):
        # arrange
        repo_nomenclatures = sorted(
            [
                nomenclature_repo_dto_factory(name='nomenclature_1'),
                nomenclature_repo_dto_factory(name='nomenclature_2'),
                nomenclature_repo_dto_factory(name='nomenclature_3'),
            ],
            key=lambda n: n.id,
        )
        self.repo.nomenclatures_by_parent[1] = repo_nomenclatures

        query = GetNomenclaturesQuery(
            parent_id=1,
            search_str=None,
            pagination=PageSizePagination(page=1, size=10),
            sort_fields=None,
        )

        # act
        action_result: GetNomenclaturesResult = await self.action.read(query=query)
        action_result.nomenclatures.sort(key=lambda n: n.id)

        # assert
        assert len(action_result.nomenclatures) == 3
        assert action_result.total_count == 3

        for res_nomenclature, repo_nomenclature in zip(action_result.nomenclatures, repo_nomenclatures, strict=True):
            assert res_nomenclature.id == repo_nomenclature.id
            assert res_nomenclature.name == repo_nomenclature.name
            assert res_nomenclature.code == repo_nomenclature.code
