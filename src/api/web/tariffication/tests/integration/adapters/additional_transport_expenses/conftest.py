from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.web.tariffication.application.actions.get_additional_transport_expenses.query import (
    AdditionalTransportExpensesSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    GetAdditionalTransportExpenseRepoInput,
    GetAdditionalTransportExpensesRepoInput,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.extra_services_rates import (
    AdditionalTransportExpense,
    AdditionalTransportExpenseParent,
)
from src.tariffication.adapters.db.models.reference_books import Nomenclature
from src.tariffication.domain.enums import VehicleTypesEnum


@pytest.fixture
def create_additional_transport_expense_parent(db_session: AsyncSession):
    async def _factory(
        *,
        name: str,
        nested_depth: int,
        parent_id: int | None = None,
    ) -> AdditionalTransportExpenseParent:
        obj = AdditionalTransportExpenseParent(
            name=name,
            guid=uuid4(),
            nested_depth=nested_depth,
            parent_id=parent_id,
        )
        db_session.add(obj)
        await db_session.flush([obj])
        return obj

    return _factory


@pytest.fixture
def create_nomenclature(db_session: AsyncSession):
    async def _factory(
        *,
        name: str,
        parent_id: int | None = None,
        ekn: str = '12345',
        is_archived: bool = False,
    ) -> Nomenclature:
        obj = Nomenclature(
            name=name,
            ekn=ekn,
            parent_id=parent_id,
            guid=uuid4(),
            is_archived=is_archived,
        )
        db_session.add(obj)
        await db_session.flush([obj])
        return obj

    return _factory


@pytest.fixture
def create_additional_transport_expense(db_session: AsyncSession):
    async def _factory(
        *,
        name: str,
        parent_id: int | None = None,
        nomenclature_id: int | None = None,
        is_delivery_rate: bool | None = None,
        is_archived: bool = False,
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
    ) -> AdditionalTransportExpense:
        obj = AdditionalTransportExpense(
            name=name,
            vehicle_type=vehicle_type,
            is_delivery_rate=is_delivery_rate,
            nomenclature_id=nomenclature_id,
            parent_id=parent_id,
            is_external=False,
            is_archived=is_archived,
            guid=uuid4(),
        )
        db_session.add(obj)
        await db_session.flush([obj])
        return obj

    return _factory


@pytest.fixture
def get_additional_transport_expenses_repo_input():
    def _factory(
        *,
        parent_id: int | None = None,
        search_str: str | None = None,
        is_archived: bool | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: list[AdditionalTransportExpensesSortingEnum] | None = None,
    ) -> GetAdditionalTransportExpensesRepoInput:
        return GetAdditionalTransportExpensesRepoInput(
            parent_id=parent_id,
            search_str=search_str,
            is_archived=is_archived,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=sort_fields,
        )

    return _factory


@pytest.fixture
def get_additional_transport_expense_repo_input():
    def _factory(*, expense_id: int) -> GetAdditionalTransportExpenseRepoInput:
        return GetAdditionalTransportExpenseRepoInput(id=expense_id)

    return _factory
