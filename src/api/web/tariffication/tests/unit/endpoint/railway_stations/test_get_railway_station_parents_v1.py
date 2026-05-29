from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient
from starlette import status


class TestGetRailwayStationParentsV1Endpoint:
    def test_get__nested_tree_in_repo__returns_200_with_matching_parents(
        self,
        test_client: TestClient,
        get_railway_station_parents_url: str,
        nested_railway_stations_tree_seed,
        assert_parents_json_tree_matches: Callable[..., None],
    ) -> None:
        # arrange
        expected_parents = nested_railway_stations_tree_seed.expected_parents

        # act
        response = test_client.get(get_railway_station_parents_url)

        # assert
        assert response.status_code == status.HTTP_200_OK
        response_body = response.json()
        assert len(response_body['parents']) == len(expected_parents)
        for actual_parent, expected_parent in zip(response_body['parents'], expected_parents, strict=True):
            assert_parents_json_tree_matches(actual_parent, expected_parent)

    def test_get__no_stations_in_repo__returns_200_with_empty_parents(
        self,
        test_client: TestClient,
        get_railway_station_parents_url: str,
    ) -> None:
        # arrange

        # act
        response = test_client.get(get_railway_station_parents_url)

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {'parents': []}

    def test_get__repo_raises_exception__returns_500(
        self,
        test_client: TestClient,
        get_railway_station_parents_url: str,
        configure_tariffication_repo_get_error: RuntimeError,
    ) -> None:
        # arrange
        expected_error = configure_tariffication_repo_get_error

        # act
        response = test_client.get(get_railway_station_parents_url)

        # assert
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == {
            'message': str(expected_error),
            'code': 'UNKNOWN_EXCEPTION',
            'details': None,
        }
