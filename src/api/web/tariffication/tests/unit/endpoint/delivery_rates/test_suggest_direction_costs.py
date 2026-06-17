from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.shared_kernel.domain.finance.vat import VATEnum


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestSuggestDirectionCostsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/delivery-rates/suggest-direction-costs'
        self.headers = {'Authorization': f'Token {in_memory_session_token_key_factory()}'}
        self.period_start = '2026-01-01'
        self.period_end = '2026-12-31'

    def test_get__proper_call__return_expected(self, create_get_delivery_rate_repo_output_dto):
        # arrange
        existing_record = create_get_delivery_rate_repo_output_dto(id=1)
        self.repo.delivery_rate_details.append(existing_record)

        # act
        response = self.test_client.get(
            self.url,
            headers=self.headers,
            params={
                'periodStartAt': self.period_start,
                'periodEndAt': self.period_end,
                'loadingRegionIds': existing_record.loading_places[0].id,
            },
        )
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert len(response_json['directionCosts']) == 1
        assert response_json['directionCosts'][0]['ID'] == existing_record.direction_costs[0].id
        assert response_json['directionCosts'][0]['region'] == 'Московская область'
        assert response_json['directionCosts'][0]['vat'] == VATEnum.VAT_22_PERCENT
        assert response_json['directionCosts'][0]['loadingPlace']['type'] == LoadingPlaceTypesEnum.REGION

    def test_get__missing_period_end_at__returned_422(self):
        # act
        response = self.test_client.get(
            self.url,
            headers=self.headers,
            params={'periodStartAt': self.period_start},
        )

        # assert
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    def test_get__missing_period__returned_422(self):
        # act
        response = self.test_client.get(self.url, headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    def test_get__missing_loading_places__returned_422(self):
        # act
        response = self.test_client.get(
            self.url,
            headers=self.headers,
            params={
                'periodStartAt': self.period_start,
                'periodEndAt': self.period_end,
            },
        )

        # assert
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
