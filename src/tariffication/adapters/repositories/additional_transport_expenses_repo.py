from __future__ import annotations

from datetime import UTC, datetime
from itertools import count
from uuid import UUID

import sqlalchemy as sa

from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.tariffication.adapters.db.models.extra_services_rates import (
    AdditionalTransportExpense,
    AdditionalTransportExpenseParent,
)
from src.tariffication.adapters.db.models.reference_books import Nomenclature
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CheckAdditionalTransportExpenseExistsRepoInput,
    CheckAdditionalTransportExpenseExistsRepoOutput,
    CreateAdditionalTransportExpenseRepoInput,
    CreateAdditionalTransportExpenseRepoOutput,
)


class AdditionalTransportExpensesAlchemyRepo(AdditionalTransportExpensesAbstractRepo, AlchemyBaseRepo):
    async def create(
        self,
        input: CreateAdditionalTransportExpenseRepoInput,
    ) -> CreateAdditionalTransportExpenseRepoOutput:
        async with self.session_manager.use_transaction() as session:
            expense = AdditionalTransportExpense(
                name=input.name,
                parent_id=input.parent_id,
                nomenclature_id=input.nomenclature_id,
                is_delivery_rate=input.is_delivery_rate,
                vehicle_type=input.vehicle_type,
                is_archived=input.is_archived,
                is_external=input.is_external,
                guid=input.guid,
            )
            session.add(expense)
            await session.flush([expense])

        return CreateAdditionalTransportExpenseRepoOutput(
            id=expense.id,
            created_at=expense.created_at,
            updated_at=expense.updated_at,
            name=expense.name,
            guid=UUID(str(expense.guid)),
            parent_id=expense.parent_id,
            nomenclature_id=expense.nomenclature_id,
            is_delivery_rate=expense.is_delivery_rate,
            vehicle_type=expense.vehicle_type,
            is_archived=expense.is_archived,
            is_external=expense.is_external,
        )

    async def additional_transport_expense_exists_by_fields(
        self,
        input: CheckAdditionalTransportExpenseExistsRepoInput,
    ) -> CheckAdditionalTransportExpenseExistsRepoOutput:
        async with self.session_manager.use_session() as session:
            existing_ids = await session.scalars(
                sa.select(
                    AdditionalTransportExpense.id,
                ).where(
                    AdditionalTransportExpense.name == input.name,
                    AdditionalTransportExpense.vehicle_type == input.vehicle_type,
                    AdditionalTransportExpense.is_delivery_rate == input.is_delivery_rate,
                    AdditionalTransportExpense.parent_id == input.parent_id,
                    AdditionalTransportExpense.nomenclature_id == input.nomenclature_id,
                ),
            )

        existing_ids = tuple(existing_ids)
        return CheckAdditionalTransportExpenseExistsRepoOutput(
            is_exist=bool(existing_ids),
            present_ids=existing_ids,
        )

    async def nomenclature_exists(self, id_: int) -> ObjectsExistRepoOutput:
        exists = await self.object_exists(Nomenclature.id == id_)
        return ObjectsExistRepoOutput(is_exist=exists, missing_ids=(id_,) if not exists else None)

    async def parent_exists(self, id_: int) -> ObjectsExistRepoOutput:
        exists = await self.object_exists(AdditionalTransportExpenseParent.id == id_)

        return ObjectsExistRepoOutput(is_exist=exists, missing_ids=(id_,) if not exists else None)


class AdditionalTransportExpensesInMemoryRepo(AdditionalTransportExpensesAbstractRepo):
    def __init__(self):
        super().__init__()
        self._id_counter = count(1)
        self.created_objects: dict[int, CreateAdditionalTransportExpenseRepoInput] = {}
        self._is_nomenclature_exists = True
        self._is_parent_exists = True
        self._is_duplicate_exists = False

    async def create(
        self,
        input: CreateAdditionalTransportExpenseRepoInput,
    ) -> CreateAdditionalTransportExpenseRepoOutput:
        id_ = next(self._id_counter)
        self.created_objects[id_] = input

        return CreateAdditionalTransportExpenseRepoOutput(
            id=id_,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            name=input.name,
            guid=input.guid,
            parent_id=input.parent_id,
            nomenclature_id=input.nomenclature_id,
            is_delivery_rate=input.is_delivery_rate,
            vehicle_type=input.vehicle_type,
            is_archived=input.is_archived,
            is_external=input.is_external,
        )

    async def additional_transport_expense_exists_by_fields(
        self,
        input: CheckAdditionalTransportExpenseExistsRepoInput,
    ) -> CheckAdditionalTransportExpenseExistsRepoOutput:
        return CheckAdditionalTransportExpenseExistsRepoOutput(
            is_exist=self._is_duplicate_exists,
            present_ids=tuple(),
        )

    async def nomenclature_exists(self, id_: int) -> ObjectsExistRepoOutput:
        return ObjectsExistRepoOutput(
            is_exist=self._is_nomenclature_exists,
            missing_ids=(id_,) if not self._is_nomenclature_exists else None,
        )

    async def parent_exists(self, id_: int) -> ObjectsExistRepoOutput:
        return ObjectsExistRepoOutput(
            is_exist=self._is_parent_exists,
            missing_ids=(id_,) if not self._is_parent_exists else None,
        )
