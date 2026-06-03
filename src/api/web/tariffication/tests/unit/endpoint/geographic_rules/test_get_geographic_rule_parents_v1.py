from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.api.web.tariffication.application.repo_dto.geographic_rules import (
    GeographicRuleParentDTO,
    GeographicRuleParentsRepoOutput,
)


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetGeographicRuleParentsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(self, test_client: TestClient, tariffication_repo: TarifficationForReadInMemoryRepo):
        self.test_client = test_client
        self.repo = tariffication_repo
        self.url = 'web/v1/tariffication/geographic-rules/parents/'

    def test_get_geographic_rule_parents_endpoint__proper_call__ok(self):
        # arrange
        parent_repo_dto_01 = GeographicRuleParentDTO(id=1, name='parent_01', children=tuple())
        parent_repo_dto_02 = GeographicRuleParentDTO(id=2, name='parent_02', children=(parent_repo_dto_01,))
        parent_repo_dto_03 = GeographicRuleParentDTO(id=3, name='parent_03', children=(parent_repo_dto_02,))
        parent_repo_dto_04 = GeographicRuleParentDTO(id=4, name='parent_04', children=(parent_repo_dto_03,))
        parent_repo_dto_05 = GeographicRuleParentDTO(id=5, name='parent_05', children=tuple())

        self.repo.geographic_rule_parents_dto = GeographicRuleParentsRepoOutput(
            parents=(parent_repo_dto_04, parent_repo_dto_05),
        )

        # act
        response = self.test_client.get(self.url)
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
