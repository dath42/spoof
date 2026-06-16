from typing import Any, ClassVar

import pytest
from starlette.testclient import TestClient

from src.api.web.tariffication.v1.delivery_rates.enums import RateStatusEnum, TransportationTypesEnum
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import StatusesEnum


class TestGetDeliveryRatesEndpoint:
    DEFAULT_PARAMS: ClassVar[dict[str, int]] = {'page': 1, 'size': 100}

    @pytest.fixture(autouse=True)
    def setup(self, test_client: TestClient, tariffication_for_read_repo, in_memory_session_token_key_factory) -> None:
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/delivery-rates/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get__proper_call__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        delivery_rate = create_delivery_rate_repo_output_dto(
            loading_places='Москва, СПб',
            comment='Тестовый тариф',
        )
        self.repo.delivery_rates.append(delivery_rate)

        # act
        response = self.test_client.get(self.url, params=self._request_params(), headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == 200
        assert response_json['totalCount'] == 1
        assert len(response_json['deliveryRates']) == 1
        item = response_json['deliveryRates'][0]
        assert item['ID'] == delivery_rate.id
        assert item['loadingPlaces'] == 'Москва, СПб'
        assert item['comment'] == 'Тестовый тариф'
        assert item['status'] == RateStatusEnum.ACTIVE
        assert item['transportationType'] == TransportationTypesEnum.AUTO
        assert item['currency'] == CurrencyEnum.RUB
        assert item['responsiblePerson']['fullName'] == 'Иванов Иван'
        assert item['responsiblePerson']['division'] == 'Склад Техно'
        assert 'startAt' in item['period']

    def test_get__filter_by_delivery_type__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        auto_rate = create_delivery_rate_repo_output_dto(transportation_type=TransportationTypesEnum.AUTO)
        railway_rate = create_delivery_rate_repo_output_dto(
            transportation_type=TransportationTypesEnum.RAILWAY,
            loading_places='Казань',
        )
        self.repo.delivery_rates.extend([auto_rate, railway_rate])

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(transportationType=TransportationTypesEnum.RAILWAY),
            headers=self.headers,
        )
        response_json = response.json()

        # assert
        assert response.status_code == 200
        assert response_json['totalCount'] == 1
        assert len(response_json['deliveryRates']) == 1
        assert response_json['deliveryRates'][0]['ID'] == railway_rate.id

    def test_get__filter_by_status__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        active = create_delivery_rate_repo_output_dto(status=StatusesEnum.ACTIVE)
        draft = create_delivery_rate_repo_output_dto(status=StatusesEnum.DRAFT)
        self.repo.delivery_rates.extend([active, draft])

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(status=RateStatusEnum.DRAFT),
            headers=self.headers,
        )
        response_json = response.json()

        # assert
        assert response.status_code == 200
        assert response_json['totalCount'] == 1
        assert response_json['deliveryRates'][0]['ID'] == draft.id
        assert response_json['deliveryRates'][0]['status'] == RateStatusEnum.DRAFT

    def test_get__filter_by_currency__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        matched = create_delivery_rate_repo_output_dto(currency=CurrencyEnum.RUB)
        self.repo.delivery_rates.extend(
            [
                matched,
                create_delivery_rate_repo_output_dto(currency=CurrencyEnum.USD),
            ],
        )

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(currency=CurrencyEnum.RUB),
            headers=self.headers,
        )
        response_json = response.json()

        # assert
        assert response.status_code == 200
        assert response_json['totalCount'] == 1
        assert response_json['deliveryRates'][0]['ID'] == matched.id
        assert response_json['deliveryRates'][0]['currency'] == CurrencyEnum.RUB

    def test_get__search_by_comment__return_expected(self, create_delivery_rate_repo_output_dto):
        # arrange
        matched = create_delivery_rate_repo_output_dto(comment='особый тариф')
        self.repo.delivery_rates.extend(
            [
                matched,
                create_delivery_rate_repo_output_dto(comment='другой тариф'),
            ],
        )

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(searchStr='особ'),
            headers=self.headers,
        )
        response_json = response.json()

        # assert
        assert response.status_code == 200
        assert response_json['totalCount'] == 1
        assert response_json['deliveryRates'][0]['ID'] == matched.id

    def test_get__empty_list__return_expected(self):
        # act
        response = self.test_client.get(self.url, params=self._request_params(), headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == 200
        assert response_json['totalCount'] == 0
        assert not response_json['deliveryRates']

    def _request_params(self, **kwargs) -> dict[str, Any]:
        return {**self.DEFAULT_PARAMS, **kwargs}
