from __future__ import annotations

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.tariffication.adapters.db.models.extra_services_rates import (
    AdditionalTransportExpense,
    AdditionalTransportExpenseParent,
)
from src.tariffication.adapters.db.models.reference_books import Nomenclature
from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
    AdditionalTransportExpensesAlchemyRepo,
)
from src.tariffication.domain.enums import VehicleTypesEnum


NONEXISTENT_ID = 9_999_999_999


@pytest.fixture
def additional_transport_expenses_repo() -> AdditionalTransportExpensesAlchemyRepo:
    return AdditionalTransportExpensesAlchemyRepo(session_manager=AsyncAlchemySessionManager())


@pytest.fixture
def insert_parent(
    db_session_in_active_transaction: AsyncSession,
):
    async def _insert(
        *,
        name: str,
        parent_id: int | None = None,
        nested_depth: int = 1,
    ) -> int:
        row = AdditionalTransportExpenseParent(
            name=name,
            guid=uuid.uuid4(),
            nested_depth=nested_depth,
            parent_id=parent_id,
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def insert_nomenclature(
    db_session_in_active_transaction: AsyncSession,
):
    async def _insert(*, name: str) -> int:
        row = Nomenclature(
            name=name,
            ekn='12345',
            parent_id=None,
            guid=uuid.uuid4(),
            is_archived=False,
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def insert_expense(
    db_session_in_active_transaction: AsyncSession,
):
    async def _insert(
        *,
        name: str,
        parent_id: int | None = None,
        nomenclature_id: int | None = None,
        is_delivery_rate: bool | None = True,
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
        is_archived: bool = False,
        is_external: bool = False,
    ) -> AdditionalTransportExpense:
        row = AdditionalTransportExpense(
            name=name,
            parent_id=parent_id,
            nomenclature_id=nomenclature_id,
            is_delivery_rate=is_delivery_rate,
            vehicle_type=vehicle_type,
            is_archived=is_archived,
            is_external=is_external,
            guid=uuid.uuid4(),
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row

    return _insert
