from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from fastapi import status

from src.api.web.users.application.repo_dto.user_profile import GetUserProfileRepoOutput
from src.api.web.users.common_enums import UserRoleEnum
from src.users.domain.permissions import PermissionDomainEnum


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.users.adapters.repo import UsersForReadInMemoryRepo


class TestGetUserProfileEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        users_for_read_repo: UsersForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = users_for_read_repo
        self.url = 'web/v1/users/profile/'
        session_token = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {session_token}'}

    def test_get_user_profile_endpoint__proper_call__ok(self):
        # arrange
        expected_profile = GetUserProfileRepoOutput(
            email='test_user@logistics.ru',
            last_name=None,
            first_name=None,
            middle_name=None,
            full_name=None,
            phone=None,
            position=None,
            comment=None,
            role=UserRoleEnum.LOGIST_KC,
            permissions={PermissionDomainEnum.tariffication.tariffs_report.rw},
        )
        self.repo.objects[1] = expected_profile

        # act
        response = self.test_client.get(self.url, headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['email'] == expected_profile.email
        assert response_json['role'] == expected_profile.role.value
        assert response_json['permissions'] == list(expected_profile.permissions)

    def test_get_user_profile_endpoint__proper_call__user_not_found(self):
        # arrange
        headers = {'Authorization': f'Token {uuid4()}'}

        # act
        response = self.test_client.get(self.url, headers=headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response_json['message'] == 'Неверный API ключ'
