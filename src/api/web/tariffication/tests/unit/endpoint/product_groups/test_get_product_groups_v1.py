from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetProductGroupsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/product-groups/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get_product_groups_endpoint__proper_call__ok(self, create_product_group_in_memory_row):
        # arrange
        product_group_01 = create_product_group_in_memory_row(id=1, name='Группа 1')
        product_group_02 = create_product_group_in_memory_row(id=2, name='Группа 2')
        product_group_03 = create_product_group_in_memory_row(id=3, name='Группа 3')
        self.repo.product_groups.update(
            {
                product_group_01['id']: product_group_01,
                product_group_02['id']: product_group_02,
                product_group_03['id']: product_group_03,
            },
        )

        # act
        response = self.test_client.get(self.url, headers=self.headers, params={'page': 1, 'size': 100})
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['totalCount'] == 3
        assert len(response_json['productGroups']) == 3
        assert response_json['productGroups'][0]['ID'] == product_group_01['id']
        assert response_json['productGroups'][0]['name'] == product_group_01['name']
        assert response_json['productGroups'][1]['ID'] == product_group_02['id']
        assert response_json['productGroups'][1]['name'] == product_group_02['name']
        assert response_json['productGroups'][2]['ID'] == product_group_03['id']
        assert response_json['productGroups'][2]['name'] == product_group_03['name']

    def test_get_product_groups_endpoint__nothing_found__returned_empty(self):
        # act
        response = self.test_client.get(self.url, headers=self.headers, params={'page': 1, 'size': 100})
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['totalCount'] == 0
        assert not response_json['productGroups']
