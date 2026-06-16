from typing import Any

import pytest
from starlette.testclient import TestClient

from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.tariffication.domain.enums import BodyTypesEnum, VehicleTypesEnum


class TestGetVehicleTypesEndpoint:
    @pytest.fixture(autouse=True)
    def setup(self, test_client: TestClient, tariffication_for_read_repo, in_memory_session_token_key_factory) -> None:
        self.DEFAULT_PARAMS = {'page': 1, 'size': 100}
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/vehicle-types/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get__proper_call__return_expected(self, create_vehicle_type_repo_output_dto):
        # arrange
        vehicle_type = create_vehicle_type_repo_output_dto(name='5т тент 90м3')
        self.repo.vehicle_types.append(vehicle_type)

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(vehicleType=VehicleTypeEnum.AUTO),
            headers=self.headers,
        )
        response_json = response.json()

        # assert
        assert response.status_code == 200
        assert response_json['totalCount'] == 1
        assert len(response_json['vehicleTypes']) == 1
        assert response_json['vehicleTypes'][0]['ID'] == vehicle_type.id
        assert response_json['vehicleTypes'][0]['name'] == '5т тент 90м3'
        assert response_json['vehicleTypes'][0]['volumeUom'] == 'м3'
        assert response_json['vehicleTypes'][0]['liftingCapacityUom'] == 'т'
        assert response_json['vehicleTypes'][0]['isManipulator'] is False
        assert 'isEshopAllowed' not in response_json['vehicleTypes'][0]

    def test_get__other_vehicle_type__return_empty(self, create_vehicle_type_repo_output_dto):
        # arrange
        vehicle_type = create_vehicle_type_repo_output_dto(vehicle_type=VehicleTypesEnum.AUTO)
        self.repo.vehicle_types.append(vehicle_type)

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(vehicleType=VehicleTypeEnum.CONTAINER),
            headers=self.headers,
        )

        # assert
        assert response.status_code == 200
        response_json = response.json()
        assert response_json['totalCount'] == 0
        assert not response_json['vehicleTypes']

    def test_get__search_by_name__return_expected(self, create_vehicle_type_repo_output_dto):
        # arrange
        vehicle_type = create_vehicle_type_repo_output_dto(name='5т тент 90м3')
        self.repo.vehicle_types.extend(
            [
                vehicle_type,
                create_vehicle_type_repo_output_dto(name='10т рефрижератор'),
            ],
        )

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(vehicleType=VehicleTypeEnum.AUTO, searchStr='90м3'),
            headers=self.headers,
        )

        # assert
        assert response.status_code == 200
        response_json = response.json()
        assert response_json['totalCount'] == 1
        assert len(response_json['vehicleTypes']) == 1
        assert response_json['vehicleTypes'][0]['ID'] == vehicle_type.id

    def test_get__search_by_body_type__return_expected(self, create_vehicle_type_repo_output_dto):
        # arrange
        curtain = create_vehicle_type_repo_output_dto(
            name='5т тент 90м3',
            body_type=BodyTypesEnum.CURTAIN,
        )
        reefer = create_vehicle_type_repo_output_dto(
            name='10т рефрижератор',
            body_type=BodyTypesEnum.REEFER,
        )
        self.repo.vehicle_types.extend([curtain, reefer])

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(vehicleType=VehicleTypeEnum.AUTO, searchStr='тент'),
            headers=self.headers,
        )

        # assert
        assert response.status_code == 200
        response_json = response.json()
        assert response_json['totalCount'] == 1
        assert len(response_json['vehicleTypes']) == 1
        assert response_json['vehicleTypes'][0]['ID'] == curtain.id

    def _request_params(self, **kwargs) -> dict[str, Any]:
        return {**self.DEFAULT_PARAMS, **kwargs}
