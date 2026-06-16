from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.api.web.tariffication.application.repo_dto.regions import RegionParentRepoDTO, RegionParentsRepoOutput


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetRegionParentsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = 'web/v1/tariffication/regions/parents/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get_region_parents_endpoint__proper_call__ok(self):
        # arrange
        region_repo_dto_01 = RegionParentRepoDTO(
            id=1,
            name='region_01',
            regions=tuple(),
            is_allowed_for_query=True,
        )
        region_repo_dto_02 = RegionParentRepoDTO(
            id=2,
            name='region_02',
            regions=(region_repo_dto_01,),
            is_allowed_for_query=False,
        )
        region_repo_dto_03 = RegionParentRepoDTO(
            id=3,
            name='region_03',
            regions=(region_repo_dto_02,),
            is_allowed_for_query=True,
        )
        region_repo_dto_04 = RegionParentRepoDTO(
            id=4,
            name='region_04',
            regions=(region_repo_dto_03,),
            is_allowed_for_query=True,
        )
        region_repo_dto_05 = RegionParentRepoDTO(
            id=5,
            name='region_05',
            regions=tuple(),
            is_allowed_for_query=True,
        )

        self.repo.region_parents_dto = RegionParentsRepoOutput(regions=(region_repo_dto_04, region_repo_dto_05))

        # act
        response = self.test_client.get(self.url, headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK

        assert len(response_json['regions']) == 2

        assert response_json['regions'][0]['ID'] == region_repo_dto_04.id
        assert response_json['regions'][0]['name'] == region_repo_dto_04.name
        assert response_json['regions'][0]['isAllowedForQuery'] is region_repo_dto_04.is_allowed_for_query
        assert len(response_json['regions'][0]['regions']) == 1

        assert response_json['regions'][1]['ID'] == region_repo_dto_05.id
        assert response_json['regions'][1]['name'] == region_repo_dto_05.name
        assert response_json['regions'][1]['isAllowedForQuery'] is region_repo_dto_05.is_allowed_for_query
        assert not response_json['regions'][1]['regions']

        level_1_nested_response = response_json['regions'][0]['regions'][0]
        assert level_1_nested_response['ID'] == region_repo_dto_03.id
        assert level_1_nested_response['name'] == region_repo_dto_03.name
        assert level_1_nested_response['isAllowedForQuery'] is region_repo_dto_03.is_allowed_for_query
        assert len(level_1_nested_response['regions']) == 1

        level_2_nested_response = level_1_nested_response['regions'][0]
        assert level_2_nested_response['ID'] == region_repo_dto_02.id
        assert level_2_nested_response['name'] == region_repo_dto_02.name
        assert level_2_nested_response['isAllowedForQuery'] is region_repo_dto_02.is_allowed_for_query
        assert len(level_2_nested_response['regions']) == 1

        level_3_nested_response = level_2_nested_response['regions'][0]
        assert level_3_nested_response['ID'] == region_repo_dto_01.id
        assert level_3_nested_response['name'] == region_repo_dto_01.name
        assert level_3_nested_response['isAllowedForQuery'] is region_repo_dto_01.is_allowed_for_query
        assert not level_3_nested_response['regions']
