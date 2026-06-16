from __future__ import annotations

from collections.abc import Callable
from typing import Any, ClassVar

import pytest
from fastapi.testclient import TestClient
from starlette import status

from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetRailwayStationsV1Endpoint:
    DEFAULT_PARAMS: ClassVar[dict[str, int]] = {'page': 1, 'size': 100}

    @pytest.fixture(autouse=True)
    def setup(self, test_client, tariffication_for_read_repo, in_memory_session_token_key_factory):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/railway-stations/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    @staticmethod
    def _request_params(**kwargs: int | str) -> dict[str, int | str]:
        return {**TestGetRailwayStationsV1Endpoint.DEFAULT_PARAMS, **kwargs}

    def test_get__stations_exist_for_parent__returns_200_with_correct_station_mapping(
        self,
        railway_stations_flat_seed,
        assert_railway_station_json_matches: Callable[[dict[str, Any], tuple[int, str, str]], None],
    ) -> None:
        # arrange
        seed = railway_stations_flat_seed

        # act
        response = self.test_client.get(
            self.url,
            params=self._request_params(parentID=seed.parent_id),
            headers=self.headers,
        )

        # assert
        assert response.status_code == status.HTTP_200_OK
        response_body = response.json()
        assert len(response_body['railwayStations']) == 2
        assert_railway_station_json_matches(
            response_body['railwayStations'][0],
            (seed.first_station_id, seed.first_station_name, seed.first_station_esr_code),
        )
        assert_railway_station_json_matches(
            response_body['railwayStations'][1],
            (seed.second_station_id, seed.second_station_name, seed.second_station_esr_code),
        )

    def test_get__search_str_matches_name_or_esr_code__returns_200_with_filtered_stations(
        self,
    ) -> None:
        # arrange
        parent_id = self.repo.add_station(name='search-parent', esr_code='620001')
        station_by_name_id = self.repo.add_station(
            name='north terminal',
            esr_code='620002',
            railway_station_id=parent_id,
        )
        station_by_esr_id = self.repo.add_station(
            name='south terminal',
            esr_code='777123',
            railway_station_id=parent_id,
        )
        self.repo.add_station(
            name='west station',
            esr_code='620004',
            railway_station_id=parent_id,
        )

        # act
        response_by_name = self.test_client.get(
            self.url,
            params=self._request_params(parentID=parent_id, searchStr='north'),
            headers=self.headers,
        )
        response_by_esr = self.test_client.get(
            self.url,
            params=self._request_params(parentID=parent_id, searchStr='123'),
            headers=self.headers,
        )

        # assert
        assert response_by_name.status_code == status.HTTP_200_OK
        assert response_by_esr.status_code == status.HTTP_200_OK
        assert [station['ID'] for station in response_by_name.json()['railwayStations']] == [station_by_name_id]
        assert [station['ID'] for station in response_by_esr.json()['railwayStations']] == [station_by_esr_id]

    def test_get__archived_station_exists_for_parent__returns_200_without_archived_station(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
    ) -> None:
        # arrange
        parent_id = tariffication_for_read_repo.add_station(name='archived-parent', esr_code='630001')
        active_station_id = tariffication_for_read_repo.add_station(
            name='active-station',
            esr_code='630002',
            railway_station_id=parent_id,
        )
        archived_station_id = tariffication_for_read_repo.add_station(
            name='archived-station',
            esr_code='630003',
            railway_station_id=parent_id,
            is_archived=True,
        )

        # act
        response = test_client.get(
            self.url,
            params=self._request_params(parentID=parent_id),
            headers=self.headers,
        )

        # assert
        assert response.status_code == status.HTTP_200_OK
        returned_ids = [station['ID'] for station in response.json()['railwayStations']]
        assert returned_ids == [active_station_id]
        assert archived_station_id not in returned_ids

    def test_get__repo_raises_exception__returns_500(
        self,
        test_client: TestClient,
        configure_tariffication_repo_get_error: RuntimeError,
    ) -> None:
        # arrange
        expected_error = configure_tariffication_repo_get_error

        # act
        response = test_client.get(self.url, params=self.DEFAULT_PARAMS, headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == {
            'message': str(expected_error),
            'code': 'UNKNOWN_EXCEPTION',
            'details': None,
        }
