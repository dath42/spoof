import pytest
from starlette.testclient import TestClient


class TestGetAdditionalTransportExpensesEndpoint:
    @pytest.fixture(autouse=True)
    def setup(self, test_client: TestClient, tariffication_for_read_repo, in_memory_session_token_key_factory) -> None:
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.default_headers = {
            'Authorization': f'Token {in_memory_session_token_key_factory()}',
        }
        self.url = '/web/v1/tariffication/additional-transport-expenses/'

    def test_get__proper_call_no_additional_transport_expenses__return_empty(
        self,
        get_additional_transport_expenses_input_query_factory,
    ):
        # arrange
        input_query = get_additional_transport_expenses_input_query_factory(parent_id=1, page_size=10, page_number=1)

        # act
        response = self.test_client.get(self.url, params=input_query, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == 200
        assert not response_json['additionalTransportExpenses']
        assert response_json['totalCount'] == 0

    def test_get__proper_call__return_expected(
        self,
        additional_transport_expense_repo_dto_factory,
        get_additional_transport_expenses_input_query_factory,
    ):
        # arrange
        repo_expenses = sorted(
            [
                additional_transport_expense_repo_dto_factory(name='expense_1'),
                additional_transport_expense_repo_dto_factory(name='expense_2'),
                additional_transport_expense_repo_dto_factory(name='expense_3'),
            ],
            key=lambda expense: expense.id,
        )
        self.repo.additional_transport_expenses_by_parent[1] = repo_expenses

        input_query = get_additional_transport_expenses_input_query_factory(parent_id=1, page_size=10, page_number=1)

        # act
        response = self.test_client.get(self.url, params=input_query, headers=self.default_headers)
        response_json = response.json()
        response_expenses = sorted(response_json['additionalTransportExpenses'], key=lambda expense: expense['ID'])

        # assert
        assert response.status_code == 200

        assert len(response_json['additionalTransportExpenses']) == 3
        assert response_json['totalCount'] == 3

        for repo_expense, resp_expense in zip(repo_expenses, response_expenses, strict=True):
            assert repo_expense.name == resp_expense['name']
            assert repo_expense.is_delivery_rate == resp_expense['isDeliveryRate']
            assert repo_expense.id == resp_expense['ID']
