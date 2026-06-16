from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetRegionsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = 'web/v1/tariffication/regions/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get_regions_endpoint__proper_call__ok(self, create_region_in_memory_row):
        # arrange
        region_01 = create_region_in_memory_row(id=1, name='Регион 1')
        region_02 = create_region_in_memory_row(id=2, name='Регион 2')
        region_03 = create_region_in_memory_row(id=3, name='Регион 3')
        self.repo.regions.extend([region_01, region_02, region_03])

        # act
        response = self.test_client.get(self.url, params={'page': 1, 'size': 100}, headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['totalCount'] == 3
        assert len(response_json['regions']) == 3
        assert response_json['regions'][0]['ID'] == region_01['id']
        assert response_json['regions'][0]['name'] == region_01['name']
        assert response_json['regions'][1]['ID'] == region_02['id']
        assert response_json['regions'][1]['name'] == region_02['name']
        assert response_json['regions'][2]['ID'] == region_03['id']
        assert response_json['regions'][2]['name'] == region_03['name']

    def test_get_regions_endpoint__nothing_found__returned_empty(self):
        # act
        response = self.test_client.get(self.url, params={'page': 1, 'size': 100}, headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['totalCount'] == 0
        assert not response_json['regions']
