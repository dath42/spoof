from __future__ import annotations

import uuid

import pytest
from sqlalchemy import select

from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.extra_services_rates import (
    AdditionalTransportExpense,
    AdditionalTransportExpenseParent,
)
from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
    AdditionalTransportExpensesAlchemyRepo,
)
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CheckAdditionalTransportExpenseExistsRepoInput,
    CreateAdditionalTransportExpenseParentRepoInput,
    CreateAdditionalTransportExpenseRepoInput,
    ParentFlatChildRepoDTO,
    ParentFlatChildUpdateRepoDTO,
    UpdateAdditionalTransportExpenseParentRepoInput,
    UpdateAdditionalTransportExpenseRepoInput,
)
from src.tariffication.domain.enums import VehicleTypesEnum
from src.tariffication.tests.integration.repositories.additional_transport_expenses.conftest import NONEXISTENT_ID


class TestAdditionalTransportExpensesAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self, additional_transport_expenses_repo: AdditionalTransportExpensesAlchemyRepo):
        self.repo = additional_transport_expenses_repo

    @pytest.mark.asyncio
    async def test_create__valid_input__creates_expense_in_db(
        self,
        insert_parent,
        insert_nomenclature,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        parent_id = await insert_parent(name='Папка доп расходов')
        nomenclature_id = await insert_nomenclature(name='Номенклатура')
        guid = uuid.uuid4()
        repo_input = CreateAdditionalTransportExpenseRepoInput(
            name='Доп расход',
            parent_id=parent_id,
            nomenclature_id=nomenclature_id,
            is_delivery_rate=True,
            is_external=False,
            is_archived=False,
            guid=guid,
            vehicle_type=VehicleTypesEnum.AUTO,
        )

        # act
        async with assert_num_queries(1):
            result = await self.repo.create(input=repo_input)
        row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpense).where(AdditionalTransportExpense.id == result.id),
            )
        ).scalar_one_or_none()

        # assert
        assert row is not None
        assert result.id == row.id
        assert result.name == repo_input.name
        assert result.guid == guid
        assert result.parent_id == parent_id
        assert result.nomenclature_id == nomenclature_id
        assert result.is_delivery_rate is True
        assert result.vehicle_type == VehicleTypesEnum.AUTO
        assert result.is_external is False
        assert result.is_archived is False
        assert result.created_at == row.created_at
        assert result.updated_at == row.updated_at
        assert row.name == repo_input.name
        assert row.parent_id == parent_id
        assert row.nomenclature_id == nomenclature_id

    @pytest.mark.asyncio
    @pytest.mark.parametrize('nomenclature_name', [None, 'Новая номенклатура'])
    @pytest.mark.parametrize('parent_name', [None, 'Новая папка'])
    @pytest.mark.parametrize('is_delivery_rate', [None, True, False])
    @pytest.mark.parametrize('vehicle_type', list(VehicleTypesEnum))
    @pytest.mark.parametrize('is_archived', [True, False])
    async def test_update__valid_input__updates_expense_in_db(
        self,
        insert_parent,
        insert_nomenclature,
        insert_expense,
        assert_num_queries,
        db_session_in_active_transaction,
        parent_name,
        nomenclature_name,
        is_delivery_rate,
        vehicle_type,
        is_archived,
    ) -> None:
        # arrange
        existing_expense = await insert_expense(
            name='Старое название',
            parent_id=None,
            nomenclature_id=None,
            is_delivery_rate=None,
            vehicle_type=VehicleTypesEnum.AUTO,
            is_archived=False,
        )

        parent_id = None
        if parent_name is not None:
            parent_id = await insert_parent(name=parent_name)
        nomenclature_id = None
        if nomenclature_name is not None:
            nomenclature_id = await insert_nomenclature(name=nomenclature_name)

        repo_input = UpdateAdditionalTransportExpenseRepoInput(
            id=existing_expense.id,
            name='Новое название',
            parent_id=parent_id,
            nomenclature_id=nomenclature_id,
            is_delivery_rate=is_delivery_rate,
            vehicle_type=vehicle_type,
            is_archived=is_archived,
        )

        # act
        async with assert_num_queries(2):
            result = await self.repo.update(input=repo_input)
        row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpense).where(AdditionalTransportExpense.id == result.id),
            )
        ).scalar_one_or_none()

        # assert
        assert row is not None
        assert result.id == existing_expense.id
        assert result.is_external == existing_expense.is_external
        assert result.guid == existing_expense.guid
        assert result.name == repo_input.name
        assert result.parent_id == repo_input.parent_id
        assert result.nomenclature_id == repo_input.nomenclature_id
        assert result.is_delivery_rate == repo_input.is_delivery_rate
        assert result.vehicle_type == repo_input.vehicle_type
        assert result.is_archived == repo_input.is_archived
        assert result.created_at == row.created_at
        assert result.updated_at == row.updated_at

        assert row.name == repo_input.name
        assert row.parent_id == repo_input.parent_id
        assert row.nomenclature_id == repo_input.nomenclature_id
        assert row.is_delivery_rate == repo_input.is_delivery_rate
        assert row.vehicle_type == repo_input.vehicle_type
        assert row.is_archived == repo_input.is_archived

    @pytest.mark.asyncio
    async def test_additional_transport_expense_exists_by_fields__matching_expense_exists__returns_true(
        self,
        insert_expense,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        expense = await insert_expense(
            name='Доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )
        repo_input = CheckAdditionalTransportExpenseExistsRepoInput(
            name=expense.name,
            parent_id=expense.parent_id,
            nomenclature_id=expense.nomenclature_id,
            is_delivery_rate=expense.is_delivery_rate,
            vehicle_type=expense.vehicle_type,
        )

        # act
        async with assert_num_queries(1):
            result = await self.repo.additional_transport_expense_exists_by_fields(input=repo_input)

        # assert
        assert result.is_exist is True
        assert expense.id in result.present_ids

    @pytest.mark.asyncio
    async def test_additional_transport_expense_exists_by_id__expense_exists__returns_true(
        self,
        insert_expense,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        expense = await insert_expense(name='Доп расход')

        # act
        async with assert_num_queries(1):
            result = await self.repo.additional_transport_expense_exists_by_id(expense.id)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=True, missing_ids=None)

    @pytest.mark.asyncio
    async def test_additional_transport_expense_exists_by_id__expense_missing__returns_false(
        self,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # act
        async with assert_num_queries(1):
            result = await self.repo.additional_transport_expense_exists_by_id(NONEXISTENT_ID)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=False, missing_ids=(NONEXISTENT_ID,))

    @pytest.mark.asyncio
    async def test_additional_transport_expense_exists_by_fields__exclude_id_matches_self__returns_false(
        self,
        insert_expense,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        expense = await insert_expense(
            name='Доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )
        repo_input = CheckAdditionalTransportExpenseExistsRepoInput(
            name=expense.name,
            parent_id=expense.parent_id,
            nomenclature_id=expense.nomenclature_id,
            is_delivery_rate=expense.is_delivery_rate,
            vehicle_type=expense.vehicle_type,
            exclude_id=expense.id,
        )

        # act
        async with assert_num_queries(1):
            result = await self.repo.additional_transport_expense_exists_by_fields(input=repo_input)

        # assert
        assert result.is_exist is False
        assert result.present_ids == ()

    @pytest.mark.asyncio
    async def test_additional_transport_expense_exists_by_fields__another_expense_with_same_fields__returns_true(
        self,
        insert_expense,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        first_expense = await insert_expense(
            name='Доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )
        second_expense = await insert_expense(
            name='Доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )
        repo_input = CheckAdditionalTransportExpenseExistsRepoInput(
            name=second_expense.name,
            parent_id=second_expense.parent_id,
            nomenclature_id=second_expense.nomenclature_id,
            is_delivery_rate=second_expense.is_delivery_rate,
            vehicle_type=second_expense.vehicle_type,
            exclude_id=first_expense.id,
        )

        # act
        async with assert_num_queries(1):
            result = await self.repo.additional_transport_expense_exists_by_fields(input=repo_input)

        # assert
        assert result.is_exist is True
        assert second_expense.id in result.present_ids

    @pytest.mark.asyncio
    async def test_additional_transport_expense_exists_by_fields__no_matching_expense__returns_false(
        self,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        repo_input = CheckAdditionalTransportExpenseExistsRepoInput(
            name='Доп расход',
            parent_id=None,
            nomenclature_id=None,
            is_delivery_rate=True,
            vehicle_type=VehicleTypesEnum.CONTAINER,
        )

        # act
        async with assert_num_queries(1):
            result = await self.repo.additional_transport_expense_exists_by_fields(input=repo_input)

        # assert
        assert result.is_exist is False
        assert result.present_ids == ()

    @pytest.mark.asyncio
    async def test_nomenclature_exists__nomenclature_exists__returns_true(
        self,
        insert_nomenclature,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        nomenclature_id = await insert_nomenclature(name='Номенклатура')

        # act
        async with assert_num_queries(1):
            result = await self.repo.nomenclature_exists(nomenclature_id)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=True, missing_ids=None)

    @pytest.mark.asyncio
    async def test_nomenclature_exists__nomenclature_missing__returns_false(
        self,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # act
        async with assert_num_queries(1):
            result = await self.repo.nomenclature_exists(NONEXISTENT_ID)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=False, missing_ids=(NONEXISTENT_ID,))

    @pytest.mark.asyncio
    async def test_parent_exists__parent_exists__returns_true(
        self,
        insert_parent,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        parent_id = await insert_parent(name='Папка доп расходов')

        # act
        async with assert_num_queries(1):
            result = await self.repo.parent_exists(parent_id)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=True, missing_ids=None)

    @pytest.mark.asyncio
    async def test_parent_exists__parent_missing__returns_false(
        self,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # act
        async with assert_num_queries(1):
            result = await self.repo.parent_exists(NONEXISTENT_ID)

        # assert
        assert result == ObjectsExistRepoOutput(is_exist=False, missing_ids=(NONEXISTENT_ID,))

    @pytest.mark.asyncio
    async def test_create_parent__valid_input__creates_parent_in_db(
        self,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        parent_guid = uuid.uuid4()
        repo_input = CreateAdditionalTransportExpenseParentRepoInput(
            name='Папка доп расходов',
            guid=parent_guid,
            parent_id=None,
            nested_depth=1,
        )

        # act
        async with assert_num_queries(1):
            result = await self.repo.create_parent(input=repo_input)
        row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpenseParent).where(AdditionalTransportExpenseParent.id == result.id),
            )
        ).scalar_one_or_none()

        # assert
        assert result.id == row.id
        assert result.name == repo_input.name
        assert result.guid == parent_guid
        assert result.parent_id == repo_input.parent_id
        assert result.nested_depth == repo_input.nested_depth
        assert result.created_at == row.created_at
        assert result.updated_at == row.updated_at

        assert row is not None
        assert row.guid == parent_guid
        assert row.name == repo_input.name
        assert row.parent_id is None
        assert row.nested_depth == repo_input.nested_depth

    @pytest.mark.asyncio
    async def test_create_parent__with_parent__creates_nested_parent_in_db(
        self,
        insert_parent,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        parent_guid = uuid.uuid4()
        parent_id = await insert_parent(name='Родительская папка')
        repo_input = CreateAdditionalTransportExpenseParentRepoInput(
            name='Вложенная папка',
            guid=parent_guid,
            parent_id=parent_id,
            nested_depth=2,
        )

        # act
        async with assert_num_queries(1):
            result = await self.repo.create_parent(input=repo_input)
        row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpenseParent).where(AdditionalTransportExpenseParent.id == result.id),
            )
        ).scalar_one_or_none()

        # assert
        assert result.id == row.id
        assert result.name == repo_input.name
        assert result.guid == parent_guid
        assert result.parent_id == repo_input.parent_id
        assert result.nested_depth == repo_input.nested_depth
        assert result.created_at == row.created_at
        assert result.updated_at == row.updated_at

        assert row is not None
        assert row.name == repo_input.name
        assert row.guid == parent_guid
        assert row.parent_id == repo_input.parent_id
        assert row.nested_depth == repo_input.nested_depth

    @pytest.mark.asyncio
    async def test_update_parent__valid_input_without_children__updates_parent_in_db(
        self,
        insert_parent,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        existing_parent_id = await insert_parent(name='Старое название', nested_depth=0, parent_id=None)
        repo_input = UpdateAdditionalTransportExpenseParentRepoInput(
            id=existing_parent_id,
            name='Новое название',
            parent_id=None,
            nested_depth=0,
            flat_children_updates=(),
        )

        # act
        async with assert_num_queries(2):
            result = await self.repo.update_parent(input=repo_input)
        row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpenseParent).where(
                    AdditionalTransportExpenseParent.id == result.id,
                ),
            )
        ).scalar_one_or_none()

        # assert
        assert row is not None
        assert result.id == existing_parent_id
        assert result.name == repo_input.name
        assert result.guid == row.guid
        assert result.parent_id is None
        assert result.nested_depth == repo_input.nested_depth
        assert result.created_at == row.created_at
        assert result.updated_at == row.updated_at

        assert row.name == repo_input.name
        assert row.parent_id is None
        assert row.nested_depth == repo_input.nested_depth

    @pytest.mark.asyncio
    async def test_update_parent__with_new_parent__updates_parent_in_db(
        self,
        insert_parent,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        new_parent_id = await insert_parent(name='Новая родительская папка', nested_depth=0, parent_id=None)
        old_parent_id = await insert_parent(name='Старая родительская папка', nested_depth=0, parent_id=None)
        existing_parent_id = await insert_parent(name='Старое название', nested_depth=1, parent_id=old_parent_id)
        repo_input = UpdateAdditionalTransportExpenseParentRepoInput(
            id=existing_parent_id,
            name='Новое название',
            parent_id=new_parent_id,
            nested_depth=1,
            flat_children_updates=(),
        )

        # act
        async with assert_num_queries(2):
            result = await self.repo.update_parent(input=repo_input)
        row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpenseParent).where(
                    AdditionalTransportExpenseParent.id == result.id,
                ),
            )
        ).scalar_one_or_none()

        # assert
        assert row is not None
        assert result.id == existing_parent_id
        assert result.name == repo_input.name
        assert result.guid == row.guid
        assert result.parent_id == new_parent_id
        assert result.nested_depth == repo_input.nested_depth
        assert result.created_at == row.created_at
        assert result.updated_at == row.updated_at

        assert row.name == repo_input.name
        assert row.parent_id == new_parent_id
        assert row.nested_depth == repo_input.nested_depth

    @pytest.mark.asyncio
    async def test_update_parent__with_changed_nested_depth__updates_parent_and_children_in_db(
        self,
        insert_parent,
        db_session_in_active_transaction,
        assert_num_queries,
    ) -> None:
        # arrange
        existing_parent_id = await insert_parent(name='Корневая папка', nested_depth=0, parent_id=None)
        child_id = await insert_parent(name='Вложенная папка', nested_depth=1, parent_id=existing_parent_id)
        child_child_id = await insert_parent(name='Вложенная вложенная папка', nested_depth=2, parent_id=child_id)
        new_root_id = await insert_parent(name='Корневая папка 2', nested_depth=0, parent_id=None)

        repo_input = UpdateAdditionalTransportExpenseParentRepoInput(
            id=existing_parent_id,
            name='Перемещённая папка',
            parent_id=new_root_id,
            nested_depth=1,
            flat_children_updates=(
                ParentFlatChildUpdateRepoDTO(id=child_id, nested_depth=2),
                ParentFlatChildUpdateRepoDTO(id=child_child_id, nested_depth=3),
            ),
        )

        # act
        async with assert_num_queries(3):
            result = await self.repo.update_parent(input=repo_input)
        updated_parent_row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpenseParent).where(
                    AdditionalTransportExpenseParent.id == existing_parent_id
                ),
            )
        ).scalar_one()
        updated_child_row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpenseParent).where(AdditionalTransportExpenseParent.id == child_id),
            )
        ).scalar_one()
        updated_child_child_row = (
            await db_session_in_active_transaction.execute(
                select(AdditionalTransportExpenseParent).where(
                    AdditionalTransportExpenseParent.id == child_child_id,
                ),
            )
        ).scalar_one()

        # assert
        assert result.id == existing_parent_id
        assert result.name == repo_input.name
        assert result.guid == updated_parent_row.guid
        assert result.parent_id == new_root_id
        assert result.nested_depth == 1

        assert updated_parent_row.name == repo_input.name
        assert updated_parent_row.parent_id == new_root_id
        assert updated_parent_row.nested_depth == 1
        assert updated_child_row.nested_depth == 2
        assert updated_child_child_row.nested_depth == 3

    @pytest.mark.asyncio
    async def test_get_parent_by_id__parent_without_children__returns_parent_only(
        self,
        insert_parent,
        assert_num_queries,
    ) -> None:
        # arrange
        parent_id = await insert_parent(name='Папка без детей')

        # act
        async with assert_num_queries(2):
            result = await self.repo.get_parent_by_id(parent_id, with_children_lock=False)

        # assert
        assert result.id == parent_id
        assert result.name == 'Папка без детей'
        assert result.nested_depth == 1
        assert not result.flat_children

    @pytest.mark.asyncio
    async def test_get_parent_by_id__parent_with_nested_children__returns_flat_children(
        self,
        insert_parent,
        assert_num_queries,
    ) -> None:
        # arrange
        root_id = await insert_parent(name='Корневая папка')
        child_id = await insert_parent(name='Вложенная папка', parent_id=root_id, nested_depth=2)
        child_child_id = await insert_parent(name='Вложенная вложенная папка', parent_id=child_id, nested_depth=3)

        # act
        async with assert_num_queries(4):
            result = await self.repo.get_parent_by_id(root_id, with_children_lock=False)

        # assert
        assert result.id == root_id
        assert result.name == 'Корневая папка'
        assert result.nested_depth == 1
        assert len(result.flat_children) == 2
        assert result.flat_children == (
            ParentFlatChildRepoDTO(id=child_id, name='Вложенная папка', nested_depth=2),
            ParentFlatChildRepoDTO(id=child_child_id, name='Вложенная вложенная папка', nested_depth=3),
        )

    @pytest.mark.asyncio
    async def test_get_parent_by_id__intermediate_parent__returns_only_descendants(
        self,
        insert_parent,
        assert_num_queries,
    ) -> None:
        # arrange
        root_id = await insert_parent(name='Корневая папка')
        child_id = await insert_parent(name='Вложенная папка', parent_id=root_id, nested_depth=2)
        child_child_id = await insert_parent(name='Вложенная вложенная папка', parent_id=child_id, nested_depth=3)

        # act
        async with assert_num_queries(3):
            result = await self.repo.get_parent_by_id(child_id, with_children_lock=False)

        # assert
        assert result.id == child_id
        assert result.name == 'Вложенная папка'
        assert result.nested_depth == 2
        assert len(result.flat_children) == 1
        assert result.flat_children == (
            ParentFlatChildRepoDTO(id=child_child_id, name='Вложенная вложенная папка', nested_depth=3),
        )

    @pytest.mark.asyncio
    async def test_get_parent_by_id__parent_not_exist__raise_exception(
        self,
        insert_parent,
    ) -> None:
        # arrange

        # act
        with pytest.raises(NotFoundException) as exc:
            await self.repo.get_parent_by_id(999, with_children_lock=False)

        # assert
        assert exc.value.code == 'PARENT_EXISTS'
        assert exc.value.details == {'not_existing_parent_id': 999}
        assert str(exc.value) == 'Родительская папка не найдена.'
