from __future__ import annotations

from datetime import UTC, datetime
from itertools import count
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import load_only, noload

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
    UpdateAdditionalTransportExpenseRepoInput,
    UpdateAdditionalTransportExpenseRepoOutput,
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

    async def update(
        self,
        input: UpdateAdditionalTransportExpenseRepoInput,
    ) -> UpdateAdditionalTransportExpenseRepoOutput:
        async with self.session_manager.use_transaction() as session:
            await session.execute(
                sa.update(
                    AdditionalTransportExpense,
                )
                .where(
                    AdditionalTransportExpense.id == input.id,
                )
                .values(
                    name=input.name,
                    parent_id=input.parent_id,
                    nomenclature_id=input.nomenclature_id,
                    is_delivery_rate=input.is_delivery_rate,
                    is_archived=input.is_archived,
                    vehicle_type=input.vehicle_type,
                )
            )
            expense = (
                await session.execute(
                    sa.select(
                        AdditionalTransportExpense,
                    )
                    .where(
                        AdditionalTransportExpense.id == input.id,
                    )
                    .options(
                        load_only(
                            AdditionalTransportExpense.id,
                            AdditionalTransportExpense.created_at,
                            AdditionalTransportExpense.updated_at,
                            AdditionalTransportExpense.name,
                            AdditionalTransportExpense.guid,
                            AdditionalTransportExpense.parent_id,
                            AdditionalTransportExpense.nomenclature_id,
                            AdditionalTransportExpense.is_delivery_rate,
                            AdditionalTransportExpense.vehicle_type,
                            AdditionalTransportExpense.is_archived,
                            AdditionalTransportExpense.is_external,
                        ),
                        noload(AdditionalTransportExpense.nomenclature),
                        noload(AdditionalTransportExpense.parent),
                        noload(AdditionalTransportExpense.direction_conditions),
                    )
                    .execution_options(
                        populate_existing=True,
                    ),
                )
            ).scalar_one()

            return UpdateAdditionalTransportExpenseRepoOutput(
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
        conditions = [
            AdditionalTransportExpense.name == input.name,
            AdditionalTransportExpense.vehicle_type == input.vehicle_type,
            AdditionalTransportExpense.is_delivery_rate == input.is_delivery_rate,
            AdditionalTransportExpense.parent_id == input.parent_id,
            AdditionalTransportExpense.nomenclature_id == input.nomenclature_id,
        ]
        if input.exclude_id is not None:
            conditions.append(AdditionalTransportExpense.id != input.exclude_id)

        async with self.session_manager.use_session() as session:
            existing_ids = await session.scalars(
                sa.select(
                    AdditionalTransportExpense.id,
                ).where(
                    *conditions,
                ),
            )

        existing_ids = tuple(existing_ids)
        return CheckAdditionalTransportExpenseExistsRepoOutput(
            is_exist=bool(existing_ids),
            present_ids=existing_ids,
        )

    async def additional_transport_expense_exists_by_id(self, id_: int) -> ObjectsExistRepoOutput:
        exists = await self.object_exists(AdditionalTransportExpense.id == id_)
        return ObjectsExistRepoOutput(is_exist=exists, missing_ids=(id_,) if not exists else None)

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
        self.updated_objects: dict[int, UpdateAdditionalTransportExpenseRepoInput] = {}
        self._is_nomenclature_exists = True
        self._is_parent_exists = True
        self._is_duplicate_exists = False
        self._is_expense_exists = True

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

    async def update(
        self,
        input: UpdateAdditionalTransportExpenseRepoInput,
    ) -> UpdateAdditionalTransportExpenseRepoOutput:
        self.updated_objects[input.id] = input
        created_input = self.created_objects[input.id]

        return UpdateAdditionalTransportExpenseRepoOutput(
            id=input.id,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            name=input.name,
            guid=created_input.guid,
            parent_id=input.parent_id,
            nomenclature_id=input.nomenclature_id,
            is_delivery_rate=input.is_delivery_rate,
            vehicle_type=input.vehicle_type,
            is_archived=input.is_archived,
            is_external=created_input.is_external,
        )

    async def additional_transport_expense_exists_by_fields(
        self,
        input: CheckAdditionalTransportExpenseExistsRepoInput,
    ) -> CheckAdditionalTransportExpenseExistsRepoOutput:
        present_ids = tuple(
            expense_id
            for expense_id, expense_input in self.created_objects.items()
            if expense_id != input.exclude_id
            and expense_input.name == input.name
            and expense_input.parent_id == input.parent_id
            and expense_input.nomenclature_id == input.nomenclature_id
            and expense_input.is_delivery_rate == input.is_delivery_rate
            and expense_input.vehicle_type == input.vehicle_type
        )
        if self._is_duplicate_exists and not present_ids:
            return CheckAdditionalTransportExpenseExistsRepoOutput(is_exist=True, present_ids=tuple())
        return CheckAdditionalTransportExpenseExistsRepoOutput(
            is_exist=bool(present_ids),
            present_ids=present_ids,
        )

    async def additional_transport_expense_exists_by_id(self, id_: int) -> ObjectsExistRepoOutput:
        return ObjectsExistRepoOutput(
            is_exist=id_ in self.created_objects,
            missing_ids=(id_,) if id_ not in self.created_objects else None,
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
