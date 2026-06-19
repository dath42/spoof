from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import pytest

from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.config import settings
from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
    AdditionalTransportExpensesInMemoryRepo,
)
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CreateAdditionalTransportExpenseParentRepoOutput,
    CreateAdditionalTransportExpenseRepoInput,
)
from src.tariffication.domain.enums import VehicleTypesEnum


@pytest.fixture
def get_additional_transport_expenses_input_query_factory():
    def _factory(
        search_str: str | None = None,
        parent_id: int | None = None,
        is_archived: bool | None = None,
        page_number: int = 1,
        page_size: int = 10,
    ) -> list[tuple[str, Any]]:
        params = [
            ('page', page_number),
            ('size', page_size),
        ]
        if parent_id:
            params.append(('parentID', parent_id))
        if search_str:
            params.append(('searchStr', search_str))
        if is_archived is not None:
            params.append(('isArchived', is_archived))
        return params

    return _factory


@pytest.fixture
def add_additional_transport_expense_to_in_memory_repo():
    def _factory(
        *,
        repo: AdditionalTransportExpensesInMemoryRepo,
        name: str = 'Доп расход на транспорт',
        parent_id: int | None = None,
        nomenclature_id: int | None = None,
        is_delivery_rate: bool | None = True,
        is_external: bool = False,
        is_archived: bool = False,
        guid: UUID | None = None,
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
    ) -> int:
        id_ = uuid4().int
        repo.created_objects[id_] = CreateAdditionalTransportExpenseRepoInput(
            name=name,
            parent_id=parent_id,
            nomenclature_id=nomenclature_id,
            is_delivery_rate=is_delivery_rate,
            is_external=is_external,
            is_archived=is_archived,
            guid=guid or uuid4(),
            vehicle_type=vehicle_type,
        )
        return id_

    return _factory


@pytest.fixture
def update_additional_transport_expense_request_factory():
    def _factory(
        *,
        id_: int,
        name: str = 'Обновленный доп расход',
        parent_id: int | None = None,
        nomenclature_id: int | None = None,
        is_delivery_rate: bool = True,
        is_archived: bool = False,
        vehicle_type: VehicleTypeEnum = VehicleTypeEnum.AUTO,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            'ID': id_,
            'name': name,
            'isDeliveryRate': is_delivery_rate,
            'isArchived': is_archived,
            'vehicleType': vehicle_type.value,
        }
        if parent_id is not None:
            body['parentID'] = parent_id
        if nomenclature_id is not None:
            body['nomenclatureID'] = nomenclature_id
        return body

    return _factory


@pytest.fixture
def create_additional_transport_expense_parent_request_factory():
    def _factory(
        *,
        name: str = 'Папка доп расходов',
        parent_id: int | None = None,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {'name': name}
        if parent_id is not None:
            body['parentID'] = parent_id
        return body

    return _factory


@pytest.fixture
def update_additional_transport_expense_parent_request_factory():
    def _factory(
        *,
        id_: int,
        name: str = 'Обновлённая папка',
        parent_id: int | None = None,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            'ID': id_,
            'name': name,
        }
        if parent_id is not None:
            body['parentID'] = parent_id
        return body

    return _factory


@pytest.fixture
def add_additional_transport_expense_parent_to_in_memory_repo():
    def _factory(
        *,
        repo: AdditionalTransportExpensesInMemoryRepo,
        id_: int = 10,
        name: str = 'Родительская папка',
        parent_id: int | None = None,
        nested_depth: int = 1,
    ) -> int:
        now = datetime.now(UTC)
        repo.created_parents[id_] = CreateAdditionalTransportExpenseParentRepoOutput(
            id=id_,
            name=name,
            guid=uuid4(),
            parent_id=parent_id,
            nested_depth=nested_depth,
            created_at=now,
            updated_at=now,
        )
        return id_

    return _factory


@pytest.fixture
def max_additional_transport_expense_parent_nested_depth() -> int:
    return settings.tariffication_dictionaries.max_nesting_depth
