from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.api.web.tariffication.v1.delivery_rates.enums import TimeControlTypesEnum, TransportationTypesEnum
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.shared_kernel.domain.finance.vat import VATEnum


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetDeliveryRateEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/delivery-rates/{id}'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get__proper_call__return_expected(self, create_get_delivery_rate_repo_output_dto):
        # arrange
        delivery_rate_id = 1
        existing_record = create_get_delivery_rate_repo_output_dto(id=delivery_rate_id)
        self.repo.delivery_rate_details.append(existing_record)

        # act
        response = self.test_client.get(self.url.format(id=delivery_rate_id), headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['ID'] == delivery_rate_id
        assert response_json['comment'] == existing_record.comment
        assert response_json['transportationType'] == TransportationTypesEnum.AUTO
        assert response_json['currency'] == CurrencyEnum.RUB
        assert response_json['timeControlType'] == TimeControlTypesEnum.VIOLATION_WARNINGS
        assert response_json['isSumWithVat'] is True
        assert response_json['isTimeInHours'] is True
        assert len(response_json['loadingPlaces']) == 1
        assert response_json['loadingPlaces'][0]['name'] == 'Москва'
        assert response_json['loadingPlaces'][0]['type'] == LoadingPlaceTypesEnum.REGION
        assert response_json['responsiblePerson']['fullName'] == 'Иванов Иван'
        assert len(response_json['directionCosts']) == 1
        assert response_json['directionCosts'][0]['region'] == 'Московская область'
        assert response_json['directionCosts'][0]['vat'] == VATEnum.VAT_22_PERCENT

    def test_get__object_not_found__returned_404(self):
        # act
        response = self.test_client.get(self.url.format(id=999_999), headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
