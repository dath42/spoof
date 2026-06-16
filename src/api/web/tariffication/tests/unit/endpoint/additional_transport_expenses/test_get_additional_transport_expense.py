import pytest
from fastapi import status
from starlette.testclient import TestClient

from src.api.web.tariffication.common_enums import VEHICLE_TYPE_DOMAIN_ENUM_TO_SCHEMA_ENUM


class TestGetAdditionalTransportExpenseEndpoint:
    @pytest.fixture(autouse=True)
    def setup(self, test_client: TestClient, tariffication_for_read_repo, in_memory_session_token_key_factory) -> None:
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.default_headers = {
            'Authorization': f'Token {in_memory_session_token_key_factory()}',
        }
        self.url = '/web/v1/tariffication/additional-transport-expenses/{id}'

    def test_get__proper_call__return_expected(
        self,
        get_additional_transport_expense_repo_output_factory,
    ):
        # arrange
        repo_expense = get_additional_transport_expense_repo_output_factory()
        self.repo.additional_transport_expenses_details.append(repo_expense)

        # act
        response = self.test_client.get(self.url.format(id=repo_expense.id), headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['ID'] == repo_expense.id
        assert response_json['name'] == repo_expense.name
        assert response_json['isDeliveryRate'] == repo_expense.is_delivery_rate
        assert response_json['isArchived'] == repo_expense.is_archived
        assert response_json['parent']['ID'] == repo_expense.parent.id
        assert response_json['parent']['name'] == repo_expense.parent.name
        assert response_json['nomenclature']['ID'] == repo_expense.nomenclature.id
        assert response_json['nomenclature']['name'] == repo_expense.nomenclature.name
        assert response_json['vehicleType'] == VEHICLE_TYPE_DOMAIN_ENUM_TO_SCHEMA_ENUM[repo_expense.vehicle_type].value

    def test_get__expense_not_found__returned_404(self):
        # act
        response = self.test_client.get(self.url.format(id=999), headers=self.default_headers)

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
