import pytest

from src.api.web.tariffication.adapters.repositories.additional_transport_expenses import (
    AdditionalTransportExpensesForReadAlchemyRepo,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses.query import (
    AdditionalTransportExpensesSortingEnum,
)
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.domain.enums import VehicleTypesEnum as DomainVehicleTypeEnum


class TestAdditionalTransportExpensesForReadAlchemyRepo:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = AdditionalTransportExpensesForReadAlchemyRepo(
            session_manager=AsyncAlchemySessionManager(),
        )

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses_parents__proper_call_no_parents__return_empty(self, db_session):
        # act
        repo_result = await self.repo.get_additional_transport_expenses_parents()

        # assert
        assert not repo_result.parents

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses_parents__proper_call_only_top_level_exist__return_expected(
        self,
        create_additional_transport_expense_parent,
        db_session,
    ):
        # arrange
        top_parent_1 = await create_additional_transport_expense_parent(
            name='Топ Папка 1',
            nested_depth=1,
            parent_id=None,
        )
        top_parent_2 = await create_additional_transport_expense_parent(
            name='Топ Папка 2',
            nested_depth=1,
            parent_id=None,
        )

        # act
        repo_result = await self.repo.get_additional_transport_expenses_parents()
        id_to_top_parent = {parent.id: parent for parent in repo_result.parents}

        # assert
        assert len(repo_result.parents) == 2
        assert set(id_to_top_parent.keys()) == {top_parent_1.id, top_parent_2.id}

        res_parent_1 = id_to_top_parent[top_parent_1.id]
        assert not res_parent_1.children

        res_parent_2 = id_to_top_parent[top_parent_2.id]
        assert not res_parent_2.children

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses_parents__proper_call_three_levels_exist__return_expected(
        self,
        create_additional_transport_expense_parent,
        db_session,
    ):
        # arrange
        top_parent_1 = await create_additional_transport_expense_parent(
            name='Топ Папка 1',
            nested_depth=1,
            parent_id=None,
        )
        top_parent_2 = await create_additional_transport_expense_parent(
            name='Топ Папка 2',
            nested_depth=1,
            parent_id=None,
        )
        child_1 = await create_additional_transport_expense_parent(
            name='Дочерняя Папка 1',
            nested_depth=2,
            parent_id=top_parent_1.id,
        )
        child_2 = await create_additional_transport_expense_parent(
            name='Дочерняя Папка 2',
            nested_depth=3,
            parent_id=child_1.id,
        )

        # act
        repo_result = await self.repo.get_additional_transport_expenses_parents()
        id_to_top_parent = {parent.id: parent for parent in repo_result.parents}

        # assert
        assert len(repo_result.parents) == 2
        assert set(id_to_top_parent.keys()) == {top_parent_1.id, top_parent_2.id}

        res_parent_1 = id_to_top_parent[top_parent_1.id]
        assert len(res_parent_1.children) == 1

        res_child_1 = res_parent_1.children[0]
        assert res_child_1.id == child_1.id
        assert len(res_child_1.children) == 1

        res_child_2 = res_child_1.children[0]
        assert res_child_2.id == child_2.id
        assert not res_child_2.children

        res_parent_2 = id_to_top_parent[top_parent_2.id]
        assert not res_parent_2.children

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses__proper_call_no_expenses__return_empty(
        self,
        db_session,
        get_additional_transport_expenses_repo_input,
        assert_num_queries,
    ):
        # arrange
        repo_input = get_additional_transport_expenses_repo_input(parent_id=1)

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_additional_transport_expenses(input=repo_input)

        # assert
        assert not repo_result.additional_transport_expenses
        assert repo_result.total_count == 0

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses__proper_call__return_expected(
        self,
        create_additional_transport_expense,
        create_additional_transport_expense_parent,
        db_session,
        get_additional_transport_expenses_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent = await create_additional_transport_expense_parent(
            name='Топ Папка 1',
            nested_depth=1,
            parent_id=None,
        )
        other_parent = await create_additional_transport_expense_parent(
            name='Другая папка',
            nested_depth=1,
            parent_id=None,
        )
        expense_1 = await create_additional_transport_expense(
            name='Доп. расход 1',
            parent_id=parent.id,
            is_delivery_rate=True,
        )
        expense_2 = await create_additional_transport_expense(
            name='Доп. расход 2',
            parent_id=parent.id,
            is_delivery_rate=False,
        )
        await create_additional_transport_expense(name='Доп. расход 3', parent_id=other_parent.id)

        repo_input = get_additional_transport_expenses_repo_input(
            parent_id=parent.id,
            sort_fields=[AdditionalTransportExpensesSortingEnum.ID_ASC],
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_additional_transport_expenses(input=repo_input)

        # assert
        assert len(repo_result.additional_transport_expenses) == 2
        assert repo_result.total_count == 2

        assert repo_result.additional_transport_expenses[0].id == expense_1.id
        assert repo_result.additional_transport_expenses[0].name == expense_1.name
        assert repo_result.additional_transport_expenses[0].code == str(expense_1.id)
        assert repo_result.additional_transport_expenses[0].is_delivery_rate is expense_1.is_delivery_rate

        assert repo_result.additional_transport_expenses[1].id == expense_2.id
        assert repo_result.additional_transport_expenses[1].name == expense_2.name
        assert repo_result.additional_transport_expenses[1].code == str(expense_2.id)
        assert repo_result.additional_transport_expenses[1].is_delivery_rate is expense_2.is_delivery_rate

    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses__search_by_name__return_expected(
        self,
        create_additional_transport_expense,
        create_additional_transport_expense_parent,
        db_session,
        get_additional_transport_expenses_repo_input,
        assert_num_queries,
    ):
        # arrange
        parent = await create_additional_transport_expense_parent(
            name='Топ Папка 1',
            nested_depth=1,
            parent_id=None,
        )
        matched = await create_additional_transport_expense(name='Доставка', parent_id=parent.id)
        await create_additional_transport_expense(name='Погрузка', parent_id=parent.id)

        repo_input = get_additional_transport_expenses_repo_input(
            parent_id=parent.id,
            search_str='дост',
            sort_fields=[AdditionalTransportExpensesSortingEnum.ID_ASC],
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_additional_transport_expenses(input=repo_input)

        # assert
        assert len(repo_result.additional_transport_expenses) == 1
        assert repo_result.total_count == 1

        assert repo_result.additional_transport_expenses[0].id == matched.id
        assert repo_result.additional_transport_expenses[0].name == matched.name
        assert repo_result.additional_transport_expenses[0].code == str(matched.id)
        assert repo_result.additional_transport_expenses[0].is_delivery_rate is matched.is_delivery_rate

    @pytest.mark.parametrize(
        ('is_archived', 'expected_name'),
        [
            (True, 'Архивный расход'),
            (False, 'Активный расход'),
        ],
    )
    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses__filter_by_is_archived__return_expected(
        self,
        create_additional_transport_expense,
        create_additional_transport_expense_parent,
        db_session,
        get_additional_transport_expenses_repo_input,
        assert_num_queries,
        is_archived: bool,
        expected_name: str,
    ):
        # arrange
        parent = await create_additional_transport_expense_parent(
            name='Топ Папка 1',
            nested_depth=1,
            parent_id=None,
        )
        active = await create_additional_transport_expense(
            name='Активный расход',
            parent_id=parent.id,
            is_archived=False,
        )
        archived = await create_additional_transport_expense(
            name='Архивный расход',
            parent_id=parent.id,
            is_archived=True,
        )

        repo_input = get_additional_transport_expenses_repo_input(
            parent_id=parent.id,
            is_archived=is_archived,
            sort_fields=[AdditionalTransportExpensesSortingEnum.ID_ASC],
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_additional_transport_expenses(input=repo_input)

        # assert
        assert len(repo_result.additional_transport_expenses) == 1
        assert repo_result.total_count == 1

        expected = archived if is_archived else active
        assert repo_result.additional_transport_expenses[0].id == expected.id
        assert repo_result.additional_transport_expenses[0].name == expected_name
        assert repo_result.additional_transport_expenses[0].code == str(expected.id)
        assert repo_result.additional_transport_expenses[0].is_delivery_rate is expected.is_delivery_rate

    @pytest.mark.parametrize(
        ('sort_fields', 'expected_names'),
        [
            ([AdditionalTransportExpensesSortingEnum.NAME_ASC], ['Доставка', 'Погрузка']),
            ([AdditionalTransportExpensesSortingEnum.NAME_DESC], ['Погрузка', 'Доставка']),
            ([AdditionalTransportExpensesSortingEnum.ID_ASC], ['Доставка', 'Погрузка']),
            ([AdditionalTransportExpensesSortingEnum.ID_DESC], ['Погрузка', 'Доставка']),
            ([AdditionalTransportExpensesSortingEnum.CODE_ASC], ['Доставка', 'Погрузка']),
            ([AdditionalTransportExpensesSortingEnum.CODE_DESC], ['Погрузка', 'Доставка']),
            ([AdditionalTransportExpensesSortingEnum.IS_DELIVERY_RATE_ASC], ['Доставка', 'Погрузка']),
            ([AdditionalTransportExpensesSortingEnum.IS_DELIVERY_RATE_DESC], ['Погрузка', 'Доставка']),
        ],
    )
    @pytest.mark.asyncio
    async def test_get_additional_transport_expenses__sorting__return_expected(
        self,
        create_additional_transport_expense,
        create_additional_transport_expense_parent,
        db_session,
        get_additional_transport_expenses_repo_input,
        assert_num_queries,
        sort_fields: list[AdditionalTransportExpensesSortingEnum],
        expected_names: list[str],
    ):
        # arrange
        parent = await create_additional_transport_expense_parent(
            name='Топ Папка 1',
            nested_depth=1,
            parent_id=None,
        )
        await create_additional_transport_expense(
            name='Доставка',
            parent_id=parent.id,
            is_delivery_rate=False,
        )
        await create_additional_transport_expense(
            name='Погрузка',
            parent_id=parent.id,
            is_delivery_rate=True,
        )

        repo_input = get_additional_transport_expenses_repo_input(
            parent_id=parent.id,
            sort_fields=sort_fields,
        )

        # act
        async with assert_num_queries(2):
            repo_result = await self.repo.get_additional_transport_expenses(input=repo_input)

        # assert
        assert repo_result.total_count == 2
        assert [expense.name for expense in repo_result.additional_transport_expenses] == expected_names

    @pytest.mark.asyncio
    @pytest.mark.parametrize('parent_name', [None, 'Папка доп расходов'])
    @pytest.mark.parametrize('nomenclature_name', [None, 'Номенклатура'])
    @pytest.mark.parametrize('is_archived', [False, True])
    @pytest.mark.parametrize('is_delivery_rate', [None, False, True])
    @pytest.mark.parametrize('vehicle_type', list(DomainVehicleTypeEnum))
    async def test_get_additional_transport_expense__proper_call__return_expected(
        self,
        db_session,
        create_additional_transport_expense,
        create_additional_transport_expense_parent,
        create_nomenclature,
        get_additional_transport_expense_repo_input,
        assert_num_queries,
        parent_name,
        nomenclature_name,
        is_archived,
        is_delivery_rate,
        vehicle_type,
    ):
        # arrange
        parent_id = None
        if parent_name:
            parent_id = (await create_additional_transport_expense_parent(name=parent_name, nested_depth=1)).id
        nomenclature_id = None
        if nomenclature_name:
            nomenclature_id = (await create_nomenclature(name=nomenclature_name)).id

        repo_expense = await create_additional_transport_expense(
            name='Доп расход 1',
            parent_id=parent_id,
            nomenclature_id=nomenclature_id,
            is_delivery_rate=is_delivery_rate,
            vehicle_type=vehicle_type,
            is_archived=is_archived,
        )
        repo_input = get_additional_transport_expense_repo_input(expense_id=repo_expense.id)

        # act
        async with assert_num_queries(1):
            repo_result = await self.repo.get_additional_transport_expense(input=repo_input)

        # assert
        assert repo_result.id == repo_expense.id
        assert repo_result.name == 'Доп расход 1'
        assert repo_result.is_delivery_rate is is_delivery_rate
        assert repo_result.is_archived is is_archived
        assert repo_result.vehicle_type is vehicle_type

        if parent_name:
            assert repo_result.parent.id == parent_id
            assert repo_result.parent.name == parent_name
        else:
            assert repo_result.parent is None

        if nomenclature_name:
            assert repo_result.nomenclature.id == nomenclature_id
            assert repo_result.nomenclature.name == nomenclature_name
        else:
            assert repo_result.nomenclature is None

    @pytest.mark.asyncio
    async def test_get_additional_transport_expense__expense_not_found__raised_exception(
        self,
        db_session,
        get_additional_transport_expense_repo_input,
    ):
        # arrange
        repo_input = get_additional_transport_expense_repo_input(expense_id=999)

        # act
        with pytest.raises(NotFoundException) as exc:
            await self.repo.get_additional_transport_expense(input=repo_input)

        # assert
        assert exc.value.code == 'ADDITIONAL_TRANSPORT_EXPENSES_NOT_FOUND'
        assert str(exc.value) == 'Доп расходы по транспорту id=999 не найдены'
