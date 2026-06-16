from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from fastapi import status

from src.tariffication.domain.product_groups.repo_dto import ProductGroupRepoOutput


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
            'id': 1,
            'name': 'TEST_PROGUCT_GROUP',
            'isAllProductsInGroupRequired': True,
            'nomenclatureIds': [1],
            'parentId': 1,
            'isArchived': True,
        }
        self.repo.objects[1] = ProductGroupRepoOutput(
            id=1,
            name='old_test_name',
            is_all_products_required=False,
            parent_id=1,
            is_archived=False,
            is_external=False,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            nomenclature_ids=[3],
        )
        self.repo.nomenclatures = [1, 2, 3]

        # act
        response = self.test_client.put(self.url, headers=self.headers, json=payload)

        # assert
        assert response.status_code == status.HTTP_200_OK
