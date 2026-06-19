from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
        AdditionalTransportExpensesInMemoryRepo,
    )


class TestUpdateAdditionalTransportExpenseParentsEndpoint:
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

    def test_put__proper_call__return_200(
        self,
        add_additional_transport_expense_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            nested_depth=0,
        )
        request_body = update_additional_transport_expense_parent_request_factory(
            id_=parent_id,
            name='Обновлённая папка доп расходов',
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)

        # assert
        assert response.status_code == status.HTTP_200_OK
        repo_parent = self.repo.created_parents[parent_id]
        assert repo_parent.name == 'Обновлённая папка доп расходов'
        assert repo_parent.parent_id is None
        assert repo_parent.nested_depth == 0

    def test_put__proper_call_with_new_parent__return_200(
        self,
        add_additional_transport_expense_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        updating_parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            id_=10,
            name='Обновляемая папка',
            nested_depth=0,
        )
        new_parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            id_=20,
            name='Новая родительская папка',
            nested_depth=1,
        )
        request_body = update_additional_transport_expense_parent_request_factory(
            id_=updating_parent_id,
            name='Перемещённая папка',
            parent_id=new_parent_id,
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)

        # assert
        assert response.status_code == status.HTTP_200_OK
        repo_parent = self.repo.created_parents[updating_parent_id]
        assert repo_parent.name == 'Перемещённая папка'
        assert repo_parent.parent_id == new_parent_id
        assert repo_parent.nested_depth == 2

    def test_put__updating_parent_not_found__return_404(
        self,
        update_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        request_body = update_additional_transport_expense_parent_request_factory(
            id_=999,
            name='Обновлённая папка',
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response_json['code'] == 'PARENT_EXISTS'
        assert response_json['details'] == {'not_existing_parent_id': 999}
        assert len(self.repo.created_parents) == 0

    def test_put__new_parent_not_found__return_404(
        self,
        add_additional_transport_expense_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        updating_parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            nested_depth=0,
        )
        request_body = update_additional_transport_expense_parent_request_factory(
            id_=updating_parent_id,
            name='Обновлённая папка',
            parent_id=999,
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response_json['code'] == 'PARENT_EXISTS'
        assert response_json['details'] == {'not_existing_parent_id': 999}
        assert self.repo.created_parents[updating_parent_id].name == 'Родительская папка'

    def test_put__nested_depth_exceeded__return_400(
        self,
        add_additional_transport_expense_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_request_factory,
        max_additional_transport_expense_parent_nested_depth: int,
    ):
        # arrange
        updating_parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            id_=10,
            nested_depth=0,
        )
        new_parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            id_=20,
            name='Родитель с максимальной вложенностью',
            nested_depth=max_additional_transport_expense_parent_nested_depth,
        )
        request_body = update_additional_transport_expense_parent_request_factory(
            id_=updating_parent_id,
            name='Папка с превышением вложенности',
            parent_id=new_parent_id,
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response_json['code'] == 'PARENT_NESTED_DEPTH_NOT_EXCEEDED'
        assert response_json['details'] == {
            'parent_nested_depth': max_additional_transport_expense_parent_nested_depth + 1,
            'max_nested_depth': max_additional_transport_expense_parent_nested_depth,
        }
        assert self.repo.created_parents[updating_parent_id].name == 'Родительская папка'

    def test_put__new_parent_equals_updating_parent__return_400(
        self,
        add_additional_transport_expense_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            nested_depth=0,
        )
        request_body = update_additional_transport_expense_parent_request_factory(
            id_=parent_id,
            name='Обновлённая папка',
            parent_id=parent_id,
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response_json['message'] == 'Родительская папка не может быть текущей папкой'
        assert self.repo.created_parents[parent_id].name == 'Родительская папка'

    def test_put__new_parent_in_updating_parent_subtree__return_400(
        self,
        add_additional_transport_expense_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_request_factory,
    ):
        # arrange
        updating_parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            id_=10,
            name='Корневая папка',
            nested_depth=0,
        )
        child_parent_id = add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            id_=20,
            name='Дочерняя папка',
            parent_id=updating_parent_id,
            nested_depth=1,
        )
        add_additional_transport_expense_parent_to_in_memory_repo(
            repo=self.repo,
            id_=30,
            name='Вложенная дочерняя папка',
            parent_id=child_parent_id,
            nested_depth=2,
        )
        request_body = update_additional_transport_expense_parent_request_factory(
            id_=updating_parent_id,
            name='Обновлённая папка',
            parent_id=child_parent_id,
        )

        # act
        response = self.test_client.put(self.url, json=request_body, headers=self.default_headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response_json['message'] == 'Родительская папка не может быть одной из дочерних папок текущей папки.'
        assert self.repo.created_parents[updating_parent_id].name == 'Корневая папка'
