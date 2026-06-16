import pytest
from starlette.testclient import TestClient


class TestGetNomenclaturesEndpoint:
    @pytest.fixture(autouse=True)
    def setup(self, test_client: TestClient, tariffication_for_read_repo, in_memory_session_token_key_factory) -> None:
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/nomenclatures'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get__proper_call__return_expected(
        self,
        nomenclature_repo_dto_factory,
        get_nomenclatures_input_query_factory,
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

        input_query = get_nomenclatures_input_query_factory(parent_id=1, page_size=10, page_number=1)

        # act
        response = self.test_client.get(self.url, params=input_query, headers=self.headers)
        response_json = response.json()
        response_json['nomenclatures'].sort(key=lambda n: n['ID'])

        # assert
        assert response.status_code == 200

        assert len(response_json['nomenclatures']) == 3
        assert response_json['totalCount'] == 3

        for repo_nomenclature, resp_nomenclature in zip(
            repo_nomenclatures,
            response_json['nomenclatures'],
            strict=True,
        ):
            assert repo_nomenclature.name == resp_nomenclature['name']
            assert repo_nomenclature.code == resp_nomenclature['code']
            assert repo_nomenclature.id == resp_nomenclature['ID']

    def test_get__proper_call_without_parent__return_expected(
        self,
        nomenclature_repo_dto_factory,
        get_nomenclatures_input_query_factory,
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
        self.repo.nomenclatures_by_parent[None] = repo_nomenclatures

        input_query = get_nomenclatures_input_query_factory(parent_id=None, page_size=10, page_number=1)

        # act
        response = self.test_client.get(self.url, params=input_query, headers=self.headers)
        response_json = response.json()
        response_json['nomenclatures'].sort(key=lambda n: n['ID'])

        # assert
        assert response.status_code == 200

        assert len(response_json['nomenclatures']) == 3
        assert response_json['totalCount'] == 3

        for repo_nomenclature, resp_nomenclature in zip(
            repo_nomenclatures,
            response_json['nomenclatures'],
            strict=True,
        ):
            assert repo_nomenclature.name == resp_nomenclature['name']
            assert repo_nomenclature.code == resp_nomenclature['code']
            assert repo_nomenclature.id == resp_nomenclature['ID']
