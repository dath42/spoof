from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetCartographicPolygonsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/cartographic-polygons/'
        self.headers = {'Authorization': f'Token {in_memory_session_token_key_factory()}'}

    def test_get_cartographic_polygons_endpoint__proper_call__ok(self, create_cartographic_polygon_in_memory_row):
        # arrange
        cartographic_polygon_01 = create_cartographic_polygon_in_memory_row(id=1, name='Полигон 1')
        cartographic_polygon_02 = create_cartographic_polygon_in_memory_row(id=2, name='Полигон 2')
        cartographic_polygon_03 = create_cartographic_polygon_in_memory_row(id=3, name='Полигон 3')
        self.repo.cartographic_polygons = [cartographic_polygon_01, cartographic_polygon_02, cartographic_polygon_03]

        # act
        response = self.test_client.get(self.url, headers=self.headers, params={'page': 1, 'size': 100})
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['totalCount'] == 3
        assert len(response_json['cartographicPolygons']) == 3
        assert response_json['cartographicPolygons'][0]['ID'] == cartographic_polygon_01['id']
        assert response_json['cartographicPolygons'][0]['name'] == cartographic_polygon_01['name']
        assert response_json['cartographicPolygons'][0]['priority'] == cartographic_polygon_01['priority']
        assert response_json['cartographicPolygons'][0]['isArchived'] == cartographic_polygon_01['is_archived']
        assert response_json['cartographicPolygons'][0]['deliveryPlace']['ID'] == cartographic_polygon_01['region_id']
        assert (
            response_json['cartographicPolygons'][0]['deliveryPlace']['name'] == cartographic_polygon_01['region_name']
        )
        assert response_json['cartographicPolygons'][1]['ID'] == cartographic_polygon_02['id']
        assert response_json['cartographicPolygons'][2]['ID'] == cartographic_polygon_03['id']

    def test_get_cartographic_polygons_endpoint__nothing_found__returned_empty(self):
        # act
        response = self.test_client.get(self.url, headers=self.headers, params={'page': 1, 'size': 100})
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['totalCount'] == 0
        assert not response_json['cartographicPolygons']
