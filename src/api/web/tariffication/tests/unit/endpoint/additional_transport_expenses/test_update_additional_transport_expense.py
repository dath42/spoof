import pytest
from fastapi import status
from starlette.testclient import TestClient

from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.tariffication.domain.enums import VehicleTypesEnum


class TestUpdateAdditionalTransportExpenseEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        additional_transport_expenses_repo,
        in_memory_session_token_key_factory,
    ) -> None:
        self.test_client = test_client
        self.repo = additional_transport_expenses_repo
        self.default_headers = {
            'Authorization': f'Token {in_memory_session_token_key_factory()}',
        }
        self.url = '/web/v1/tariffication/additional-transport-expenses/'

    def test_put__proper_call__return_200(
        self,
        add_additional_transport_expense_to_in_memory_repo,
        update_additional_transport_expense_request_factory,
    ):
        # arrange
        expense_id = add_additional_transport_expense_to_in_memory_repo(repo=self.repo)
        request_body = update_additional_transport_expense_request_factory(
            id_=expense_id,
            name='Обновленный доп расход',
            is_delivery_rate=True,
            is_archived=True,
            vehicle_type=VehicleTypeEnum.CARRIAGE,
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert len(self.repo.updated_objects) == 1
        repo_dto = self.repo.updated_objects[expense_id]
        assert repo_dto.id == expense_id
        assert repo_dto.name == 'Обновленный доп расход'
        assert repo_dto.is_delivery_rate is True
        assert repo_dto.is_archived is True
        assert repo_dto.vehicle_type == VehicleTypesEnum.CARRIAGE

    def test_put__expense_not_found__return_404(
        self,
        update_additional_transport_expense_request_factory,
    ):
        # arrange
        request_body = update_additional_transport_expense_request_factory(id_=999)

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response_json['code'] == 'ADDITIONAL_TRANSPORT_EXPENSE_EXISTS'
        assert response_json['details'] == {'not_existing_additional_transport_expense_id': 999}
        assert len(self.repo.updated_objects) == 0

    def test_put__duplicate_exists__return_409(
        self,
        add_additional_transport_expense_to_in_memory_repo,
        update_additional_transport_expense_request_factory,
    ):
        # arrange
        expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=self.repo,
            name='Первый доп расход',
        )
        duplicate_expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=self.repo,
            name='Второй доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )
        request_body = update_additional_transport_expense_request_factory(
            id_=expense_id,
            name='Второй доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypeEnum.CARRIAGE,
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response_json['code'] == 'ADDITIONAL_TRANSPORT_EXPENSE_NOT_EXIST'
        assert response_json['details'] == {'existing_additional_transport_expense_id': duplicate_expense_id}
        assert len(self.repo.updated_objects) == 0
