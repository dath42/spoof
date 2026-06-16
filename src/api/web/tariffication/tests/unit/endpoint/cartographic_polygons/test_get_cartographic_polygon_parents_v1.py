from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
    CartographicPolygonParentDTO,
    CartographicPolygonParentsRepoOutput,
)


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetCartographicPolygonParentsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = 'web/v1/tariffication/cartographic-polygons/parents/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get_cartographic_polygon_parents_endpoint__proper_call__ok(self):
        # arrange
        parent_repo_dto_01 = CartographicPolygonParentDTO(id=1, name='parent_01', children=tuple())
        parent_repo_dto_02 = CartographicPolygonParentDTO(id=2, name='parent_02', children=(parent_repo_dto_01,))
        parent_repo_dto_03 = CartographicPolygonParentDTO(id=3, name='parent_03', children=(parent_repo_dto_02,))
        parent_repo_dto_04 = CartographicPolygonParentDTO(id=4, name='parent_04', children=(parent_repo_dto_03,))
        parent_repo_dto_05 = CartographicPolygonParentDTO(id=5, name='parent_05', children=tuple())

        self.repo.cartographic_polygon_parents_dto = CartographicPolygonParentsRepoOutput(
            parents=(parent_repo_dto_04, parent_repo_dto_05),
        )

        # act
        response = self.test_client.get(self.url, headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK

        assert len(response_json['parents']) == 2

        assert response_json['parents'][0]['ID'] == parent_repo_dto_04.id
        assert response_json['parents'][0]['name'] == parent_repo_dto_04.name
        assert len(response_json['parents'][0]['children']) == 1

        assert response_json['parents'][1]['ID'] == parent_repo_dto_05.id
        assert response_json['parents'][1]['name'] == parent_repo_dto_05.name
        assert not response_json['parents'][1]['children']

        level_1_nested_response = response_json['parents'][0]['children'][0]
        assert level_1_nested_response['ID'] == parent_repo_dto_03.id
        assert level_1_nested_response['name'] == parent_repo_dto_03.name
        assert len(level_1_nested_response['children']) == 1

        level_2_nested_response = level_1_nested_response['children'][0]
        assert level_2_nested_response['ID'] == parent_repo_dto_02.id
        assert level_2_nested_response['name'] == parent_repo_dto_02.name

        assert len(level_2_nested_response['children']) == 1

        level_3_nested_response = level_2_nested_response['children'][0]
        assert level_3_nested_response['ID'] == parent_repo_dto_01.id
        assert level_3_nested_response['name'] == parent_repo_dto_01.name
        assert not level_3_nested_response['children']
