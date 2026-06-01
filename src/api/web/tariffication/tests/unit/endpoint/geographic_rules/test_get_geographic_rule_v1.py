from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.repo_dto.geographic_rules import (
    GeographicRuleDeliveryPlaceRepoDTO,
    GeographicRuleParentRepoDTO,
    GeographicRuleRepoOutput,
)


if TYPE_CHECKING:
    from fastapi.testclient import TestClient


class TestGetGeographicRuleEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_repo: TarifficationForReadInMemoryRepo,
    ):
        self.test_client = test_client
        self.repo = tariffication_repo
        self.url = 'web/v1/tariffication/geographic-rules/'

    def test_get_geographic_rule_endpoint__proper_call__ok(self):
        # arrange
        geographic_rule_id = 1
        existing_record = GeographicRuleRepoOutput(
            id=geographic_rule_id,
            name='name',
            priority=4,
            polygon=(('39.88728552138921', '43.48970585633234'), ('39.98238592422051', '43.492455392335785')),
            is_archived=False,
            delivery_place=GeographicRuleDeliveryPlaceRepoDTO(id=11, name='delivery_place'),
            parent=GeographicRuleParentRepoDTO(id=22, name='parent'),
        )
        self.repo.georgaphic_rule_dto_list.append(existing_record)
        expected_polygon_output = [[coordinate[0], coordinate[1]] for coordinate in existing_record.polygon]

        # act
        response = self.test_client.get(f'{self.url}{geographic_rule_id}')
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['ID'] == geographic_rule_id
        assert response_json['name'] == existing_record.name
        assert response_json['priority'] == existing_record.priority
        assert response_json['polygon'] == expected_polygon_output
        assert response_json['isArchived'] == existing_record.is_archived
        assert response_json['deliveryPlace']['ID'] == existing_record.delivery_place.id
        assert response_json['deliveryPlace']['name'] == existing_record.delivery_place.name
        assert existing_record.parent is not None
        assert response_json['parent']['ID'] == existing_record.parent.id
        assert response_json['parent']['name'] == existing_record.parent.name

    def test_get_geographic_rule_endpoint__object_not_found__returned_404(self):
        # arrange
        geographic_rule_id = 1
        self.repo.georgaphic_rule_dto_list.clear()

        # act
        response = self.test_client.get(f'{self.url}{geographic_rule_id}')

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
