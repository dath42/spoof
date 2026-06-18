from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
        AdditionalTransportExpensesInMemoryRepo,
    )


class TestCreateAdditionalTransportExpenseParentsEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        additional_transport_expenses_repo: AdditionalTransportExpensesInMemoryRepo,
        in_memory_session_token_key_factory,
    ) -> None:
        self.test_client = test_client
        self.repo = additional_transport_expenses_repo
        self.default_headers = {
            'Authorization': f'Token {in_memory_session_token_key_factory()}',
        }
        self.url = '/web/v1/tariffication/additional-transport-expenses/parents'

    def test_post__proper_call__return_200(
        self,
        create_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        request_body = create_additional_transport_expense_parent_request_factory(
            name='Новая папка доп расходов',
        )

        # act
        response = self.test_client.post(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['ID'] == 1
        assert len(self.repo.created_parents) == 1
        repo_parent = self.repo.created_parents[1]
        assert repo_parent.name == 'Новая папка доп расходов'
        assert repo_parent.parent_id is None
        assert repo_parent.nested_depth == 0

    def test_post__proper_call_with_parent__return_200(
        self,
        add_additional_transport_expense_parent_to_in_memory_repo,
        create_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        parent_id = add_additional_transport_expense_parent_to_in_memory_repo(repo=self.repo)
        request_body = create_additional_transport_expense_parent_request_factory(
            name='Дочерняя папка',
            parent_id=parent_id,
        )

        # act
        response = self.test_client.post(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['ID'] == 1
        repo_parent = self.repo.created_parents[1]
        assert repo_parent.name == 'Дочерняя папка'
        assert repo_parent.parent_id == parent_id
        assert repo_parent.nested_depth == 2

    def test_post__parent_not_found__return_404(
        self,
        create_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        request_body = create_additional_transport_expense_parent_request_factory(
            name='Дочерняя папка',
            parent_id=999,
        )

        # act
        response = self.test_client.post(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response_json['code'] == 'PARENT_EXISTS'
        assert response_json['details'] == {'not_existing_parent_id': 999}
        assert len(self.repo.created_parents) == 0

    def test_post__nested_depth_exceeded__return_400(
        self,
        add_additional_transport_expense_parent_to_in_memory_repo,
        create_additional_transport_expense_parent_request_factory,
        max_additional_transport_expense_parent_nested_depth: int,
    ):
        # arrange
        parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            nested_depth=max_additional_transport_expense_parent_nested_depth,
        )
        request_body = create_additional_transport_expense_parent_request_factory(
            name='Папка с превышением вложенности',
            parent_id=parent_id,
        )

        # act
        response = self.test_client.post(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response_json['code'] == 'PARENT_NESTED_DEPTH_NOT_EXCEEDED'
        assert response_json['details'] == {
            'parent_nested_depth': max_additional_transport_expense_parent_nested_depth + 1,
            'max_nested_depth': max_additional_transport_expense_parent_nested_depth,
        }
        assert self.repo.created_parents.keys() == {parent_id}
