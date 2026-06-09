from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.users.adapters.repositories.users_alchemy_repo import UsersInMemoryRepo


if TYPE_CHECKING:
    from fastapi.testclient import TestClient


class TestLogoutEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        users_repo: UsersInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = users_repo
        self.url = 'web/v1/auth/logout/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_logout_endpoint__proper_call__ok(self):
        # act
        response = self.test_client.post(self.url, headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_200_OK
