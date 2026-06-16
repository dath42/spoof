import pytest
from starlette.testclient import TestClient

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetAdditionalTransportExpenseParentsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ) -> None:
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.default_headers = {
            'Authorization': f'Token {in_memory_session_token_key_factory()}',
        }
        self.url = '/web/v1/tariffication/additional-transport-expenses/parents'

    def test_get__proper_call__return_expected(self, additional_transport_expenses_parent_repo_dto_factory):
        # arrange
        child_2 = additional_transport_expenses_parent_repo_dto_factory(name='Дочерняя Папка 2', children=[])
        child_1 = additional_transport_expenses_parent_repo_dto_factory(name='Дочерняя Папка 1', children=[child_2])
        parent_1 = additional_transport_expenses_parent_repo_dto_factory(name='Топ Папка 1', children=[child_1])

        self.repo.additional_transport_expenses_parents.extend([parent_1])

        # act
        response = self.test_client.get(self.url, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == 200

        assert len(response_json['parents']) == 1
        assert response_json['parents'][0]['ID'] == parent_1.id

        res_parent_1 = response_json['parents'][0]
        assert len(res_parent_1['children']) == 1
        assert res_parent_1['children'][0]['ID'] == child_1.id

        res_parent_1_child_1 = res_parent_1['children'][0]
        assert len(res_parent_1_child_1['children']) == 1
        assert res_parent_1_child_1['children'][0]['ID'] == child_2.id

        res_parent_1_child_1_child_1 = res_parent_1_child_1['children'][0]
        assert not res_parent_1_child_1_child_1['children']
