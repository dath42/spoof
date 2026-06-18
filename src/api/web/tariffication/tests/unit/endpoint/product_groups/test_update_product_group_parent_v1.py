from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from fastapi import status

from src.tariffication.domain.product_groups.repo_dto import ProductGroupParentRepoOutput


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsInMemoryRepo


class TestUpdateProductGroupParentEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        product_groups_repo: ProductGroupsInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = product_groups_repo
        self.url = '/web/v1/tariffication/product-groups/parents'
        self.headers = {'Authorization': f'Token {in_memory_session_token_key_factory()}'}

    def test_update_product_group_parent_endpoint__proper_call__ok(self):
        # arrange
        payload = {
            'ID': 1,
            'name': 'TEST_PROGUCT_GROUP',
        }
        self.repo.parents[1] = ProductGroupParentRepoOutput(
            id=1,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            name='OLD_NAME',
            parent_id=None,
            nested_depth=0,
        )

        # act
        response = self.test_client.put(self.url, headers=self.headers, json=payload)

        # assert
        assert response.status_code == status.HTTP_200_OK
