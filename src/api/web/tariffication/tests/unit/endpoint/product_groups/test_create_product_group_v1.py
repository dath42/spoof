from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsInMemoryRepo


class TestCreateProductGroupEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        product_groups_repo: ProductGroupsInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = product_groups_repo
        self.url = '/web/v1/tariffication/product-groups/'
        self.headers = {'Authorization': f'Token {in_memory_session_token_key_factory()}'}

    def test_create_product_group_endpoint__proper_call__ok(self):
        # arrange
        payload = {
            'name': 'TEST_PROGUCT_GROUP',
            'isAllProductsInGroupRequired': True,
            'nomenclatureIds': (1,),
            'parentId': 1,
        }
        self.repo.nomenclatures = [1]

        # act
        response = self.test_client.post(self.url, headers=self.headers, json=payload)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_201_CREATED
        assert response_json['ID'] == 1
