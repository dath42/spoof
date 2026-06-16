from __future__ import annotations

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient
from starlette import status

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetRailwayStationParentsV1Endpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/railway-stations/parents'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get__nested_tree_in_repo__returns_200_with_matching_parents(
        self,
        nested_railway_stations_tree_seed,
        assert_parents_json_tree_matches: Callable[..., None],
    ) -> None:
        # arrange
        expected_parents = nested_railway_stations_tree_seed.expected_parents

        # act
        response = self.test_client.get(self.url, headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_200_OK
        response_body = response.json()
        assert len(response_body['parents']) == len(expected_parents)
        for actual_parent, expected_parent in zip(response_body['parents'], expected_parents, strict=True):
            assert_parents_json_tree_matches(actual_parent, expected_parent)

    def test_get__no_stations_in_repo__returns_200_with_empty_parents(self) -> None:
        # act
        response = self.test_client.get(self.url, headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {'parents': []}

    def test_get__repo_raises_exception__returns_500(
        self,
        configure_tariffication_repo_get_error: RuntimeError,
    ) -> None:
        # arrange
        expected_error = configure_tariffication_repo_get_error

        # act
        response = self.test_client.get(self.url, headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == {
            'message': str(expected_error),
            'code': 'UNKNOWN_EXCEPTION',
            'details': None,
        }
