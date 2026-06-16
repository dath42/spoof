from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi import status

from src.api.web.tariffication.application.repo_dto.product_groups import (
    ProductGroupNomenclatureRepoDTO,
    ProductGroupParentRepoDTO,
    ProductGroupRepoOutput,
)


if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo


class TestGetProductGroupEndpoint:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        test_client: TestClient,
        tariffication_for_read_repo: TarifficationForReadInMemoryRepo,
        in_memory_session_token_key_factory,
    ):
        self.test_client = test_client
        self.repo = tariffication_for_read_repo
        self.url = '/web/v1/tariffication/product-groups/'
        in_memory_session_token_key = in_memory_session_token_key_factory()
        self.headers = {'Authorization': f'Token {in_memory_session_token_key}'}

    def test_get_product_group_endpoint__proper_call__ok(self):
        # arrange
        product_group_id = 1
        existing_record = ProductGroupRepoOutput(
            id=product_group_id,
            name='name',
            code='1',
            is_all_products_in_group_required=True,
            is_archived=False,
            parent=ProductGroupParentRepoDTO(id=22, name='parent'),
            nomenclatures=[
                ProductGroupNomenclatureRepoDTO(id=101, name='nomenclature 1'),
                ProductGroupNomenclatureRepoDTO(id=102, name='nomenclature 2'),
            ],
        )
        self.repo.product_group_repo_output_dto = existing_record

        # act
        response = self.test_client.get(f'{self.url}{product_group_id}', headers=self.headers)
        response_json = response.json()

        # assert
        assert response.status_code == status.HTTP_200_OK
        assert response_json['ID'] == product_group_id
        assert response_json['name'] == existing_record.name
        assert response_json['code'] == existing_record.code
        assert response_json['isAllProductsInGroupRequired'] == existing_record.is_all_products_in_group_required
        assert response_json['isArchived'] == existing_record.is_archived

        assert existing_record.parent is not None
        assert response_json['parent']['ID'] == existing_record.parent.id
        assert response_json['parent']['name'] == existing_record.parent.name

        assert len(response_json['nomenclatures']) == 2
        assert response_json['nomenclatures'][0]['ID'] == existing_record.nomenclatures[0].id
        assert response_json['nomenclatures'][0]['name'] == existing_record.nomenclatures[0].name
        assert response_json['nomenclatures'][1]['ID'] == existing_record.nomenclatures[1].id
        assert response_json['nomenclatures'][1]['name'] == existing_record.nomenclatures[1].name

    def test_get_product_group_endpoint__object_not_found__returned_404(self):
        # arrange
        product_group_id = 1
        self.repo.product_group_repo_output_dto = None

        # act
        response = self.test_client.get(f'{self.url}{product_group_id}', headers=self.headers)

        # assert
        assert response.status_code == status.HTTP_404_NOT_FOUND
