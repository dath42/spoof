from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.repo_dto.cartographic_polygons import (
    CartographicPolygonDeliveryPlaceRepoDTO,
    CartographicPolygonParentRepoDTO,
    CartographicPolygonRepoOutput,
)


if TYPE_CHECKING:
    from fastapi.testclient import TestClient


class TestGetCartographicPolygonEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = 'web/v1/tariffication/cartographic-polygons/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get_cartographic_polygon_endpoint__proper_call__ok(self):
        # arrange
        cartographic_polygon_id = 1
        existing_record = CartographicPolygonRepoOutput(
            id=cartographic_polygon_id,
            name='name',
            priority=4,
            polygon=(('39.88728552138921', '43.48970585633234'), ('39.98238592422051', '43.492455392335785')),
            is_archived=False,
            delivery_place=CartographicPolygonDeliveryPlaceRepoDTO(id=11, name='delivery_place'),
            parent=CartographicPolygonParentRepoDTO(id=22, name='parent'),
        )
        self.repo.cartographic_polygon_dto_list.append(existing_record)
        expected_polygon_output = [[coordinate[0], coordinate[1]] for coordinate in existing_record.polygon]

        # act
        response = self.test_client.get(f'{self.url}{cartographic_polygon_id}', headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['ID'] == cartographic_polygon_id
        assert response_json['name'] == existing_record.name
        assert response_json['priority'] == existing_record.priority
        assert response_json['polygon'] == expected_polygon_output
        assert response_json['isArchived'] == existing_record.is_archived
        assert response_json['deliveryPlace']['ID'] == existing_record.delivery_place.id
        assert response_json['deliveryPlace']['name'] == existing_record.delivery_place.name
        assert existing_record.parent is not None
        assert response_json['parent']['ID'] == existing_record.parent.id
        assert response_json['parent']['name'] == existing_record.parent.name

    def test_get_cartographic_polygon_endpoint__object_not_found__returned_404(self):
        # arrange
        cartographic_polygon_id = 1
        self.repo.cartographic_polygon_dto_list.clear()

        # act
        response = self.test_client.get(f'{self.url}{cartographic_polygon_id}', headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
