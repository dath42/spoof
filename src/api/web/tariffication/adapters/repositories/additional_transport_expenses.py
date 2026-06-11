from typing import ClassVar

from sqlalchemy import func as sa_func
from sqlalchemy import select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import InstrumentedAttribute, joinedload, load_only

from src.api.web.tariffication.application.actions.get_additional_transport_expenses.query import (
    AdditionalTransportExpensesSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    AdditionalTransportExpenseNomenclatureDetailRepoDTO,
    AdditionalTransportExpenseParentDetailRepoDTO,
    AdditionalTransportExpenseRepoDTO,
    AdditionalTransportExpensesParentRepoDTO,
    GetAdditionalTransportExpenseRepoInput,
    GetAdditionalTransportExpenseRepoOutput,
    GetAdditionalTransportExpensesParentsRepoOutput,
    GetAdditionalTransportExpensesRepoInput,
    GetAdditionalTransportExpensesRepoOutput,
)
from src.api.web.tariffication.application.repositories.additional_transport_expenses import (
    AdditionalTransportExpensesForReadAbstractRepo,
)
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.db.models.extra_services_rates import (
    AdditionalTransportExpense,
    AdditionalTransportExpenseParent,
)
from src.tariffication.adapters.db.models.reference_books import Nomenclature


class AdditionalTransportExpensesForReadAlchemyRepo(AdditionalTransportExpensesForReadAbstractRepo, AlchemyBaseRepo):
    _ADDITIONAL_TRANSPORT_EXPENSES_SORT_MAP: ClassVar[
        dict[AdditionalTransportExpensesSortingEnum, InstrumentedAttribute]
    ] = {
        AdditionalTransportExpensesSortingEnum.ID: AdditionalTransportExpense.id,
        AdditionalTransportExpensesSortingEnum.NAME: AdditionalTransportExpense.name,
        AdditionalTransportExpensesSortingEnum.CODE: AdditionalTransportExpense.id,
        AdditionalTransportExpensesSortingEnum.IS_DELIVERY_RATE: AdditionalTransportExpense.is_delivery_rate,
    }

    async def get_additional_transport_expenses_parents(self) -> GetAdditionalTransportExpensesParentsRepoOutput:
        async with self.session_manager.use_session() as session:
            repo_parent_rows = (
                await session.execute(
                    select(
                        AdditionalTransportExpenseParent.id,
                        AdditionalTransportExpenseParent.name,
                        AdditionalTransportExpenseParent.parent_id,
                    ).order_by(
                        AdditionalTransportExpenseParent.nested_depth.asc(),
                    )
                )
            ).all()

        all_parents = {}
        top_level_parents = []
        for repo_parent_row in repo_parent_rows:
            parent = AdditionalTransportExpensesParentRepoDTO(
                id=repo_parent_row.id,
                name=repo_parent_row.name,
                children=[],
            )
            all_parents[repo_parent_row.id] = parent

            if repo_parent_row.parent_id:
                all_parents[repo_parent_row.parent_id].children.append(parent)
            else:
                top_level_parents.append(parent)

        return GetAdditionalTransportExpensesParentsRepoOutput(parents=tuple(top_level_parents))

    async def get_additional_transport_expenses(
        self,
        *,
        input: GetAdditionalTransportExpensesRepoInput,
    ) -> GetAdditionalTransportExpensesRepoOutput:
        base_stmt = select(
            AdditionalTransportExpense.id,
            AdditionalTransportExpense.name,
            AdditionalTransportExpense.is_delivery_rate,
        ).where(
            AdditionalTransportExpense.parent_id == input.parent_id,
        )
        if input.is_archived is not None:
            base_stmt = base_stmt.where(
                AdditionalTransportExpense.is_archived == input.is_archived,
            )
        if input.search_str:
            base_stmt = base_stmt.where(AdditionalTransportExpense.name.icontains(input.search_str, autoescape=True))

        sort_expressions = alchemy_sorter(
            sort_fields=input.sort_fields,
            map_field_enum_to_field_name=self._ADDITIONAL_TRANSPORT_EXPENSES_SORT_MAP,
        )
        if not sort_expressions:
            sort_expressions = [AdditionalTransportExpense.created_at.desc()]

        paginated_stmt = alchemy_paginator(stmt=base_stmt.order_by(*sort_expressions), pagination=input.pagination)

        async with self.session_manager.use_session() as session:
            result_rows = (await session.execute(paginated_stmt)).all()
            total_count_rows = await session.scalar(select(sa_func.count()).select_from(base_stmt.subquery()))

        return GetAdditionalTransportExpensesRepoOutput(
            total_count=total_count_rows,
            additional_transport_expenses=tuple(
                AdditionalTransportExpenseRepoDTO(
                    id=repo_result_row.id,
                    name=repo_result_row.name,
                    code=str(repo_result_row.id),
                    is_delivery_rate=repo_result_row.is_delivery_rate,
                )
                for repo_result_row in result_rows
            ),
        )

    async def get_additional_transport_expense(
        self,
        *,
        input: GetAdditionalTransportExpenseRepoInput,
    ) -> GetAdditionalTransportExpenseRepoOutput:
        base_stmt = (
            select(
                AdditionalTransportExpense,
            )
            .options(
                joinedload(
                    AdditionalTransportExpense.parent,
                ).load_only(
                    AdditionalTransportExpenseParent.id,
                    AdditionalTransportExpenseParent.name,
                ),
                joinedload(
                    AdditionalTransportExpense.nomenclature,
                ).load_only(
                    Nomenclature.id,
                    Nomenclature.name,
                ),
                load_only(
                    AdditionalTransportExpense.id,
                    AdditionalTransportExpense.name,
                    AdditionalTransportExpense.vehicle_type,
                    AdditionalTransportExpense.is_delivery_rate,
                    AdditionalTransportExpense.is_archived,
                ),
            )
            .where(
                AdditionalTransportExpense.id == input.id,
            )
        )
        async with self.session_manager.use_session() as session:
            try:
                result_row = (await session.execute(base_stmt)).scalar_one()
            except NoResultFound as exc:
                raise NotFoundException(
                    message=f'Доп расходы по транспорту id={input.id} не найдены',
                    code='ADDITIONAL_TRANSPORT_EXPENSES_NOT_FOUND',
                ) from exc

        return GetAdditionalTransportExpenseRepoOutput(
            id=result_row.id,
            name=result_row.name,
            is_delivery_rate=result_row.is_delivery_rate,
            is_archived=result_row.is_archived,
            vehicle_type=result_row.vehicle_type,
            parent=AdditionalTransportExpenseParentDetailRepoDTO(
                id=result_row.parent.id,
                name=result_row.parent.name,
            )
            if result_row.parent
            else None,
            nomenclature=AdditionalTransportExpenseNomenclatureDetailRepoDTO(
                id=result_row.nomenclature.id,
                name=result_row.nomenclature.name,
            )
            if result_row.nomenclature
            else None,
        )


class AdditionalTransportExpensesForReadInMemoryRepo(AdditionalTransportExpensesForReadAbstractRepo):
    _ADDITIONAL_TRANSPORT_EXPENSES_SORT_MAP: ClassVar[dict[AdditionalTransportExpensesSortingEnum, str]] = {
        AdditionalTransportExpensesSortingEnum.ID: 'id',
        AdditionalTransportExpensesSortingEnum.NAME: 'name',
        AdditionalTransportExpensesSortingEnum.CODE: 'id',
        AdditionalTransportExpensesSortingEnum.IS_DELIVERY_RATE: 'is_delivery_rate',
    }

    def __init__(self):
        super().__init__()
        self.additional_transport_expenses_parents: list[AdditionalTransportExpensesParentRepoDTO] = []
        self.additional_transport_expenses_by_parent: dict[int | None, list[AdditionalTransportExpenseRepoDTO]] = {}
        self.additional_transport_expenses_details: list[GetAdditionalTransportExpenseRepoOutput] = []

    async def get_additional_transport_expenses_parents(self) -> GetAdditionalTransportExpensesParentsRepoOutput:
        return GetAdditionalTransportExpensesParentsRepoOutput(
            parents=tuple(self.additional_transport_expenses_parents),
        )

    async def get_additional_transport_expenses(
        self,
        *,
        input: GetAdditionalTransportExpensesRepoInput,
    ) -> GetAdditionalTransportExpensesRepoOutput:
        def _sort(
            expenses: list[AdditionalTransportExpenseRepoDTO],
            sort_fields: list[AdditionalTransportExpensesSortingEnum] | None,
        ) -> list[AdditionalTransportExpenseRepoDTO]:
            if not sort_fields:
                return sorted(expenses, key=lambda item: item.id)

            sorted_expenses = list(expenses)
            for sort_field in reversed(sort_fields):
                original = type(sort_field)(sort_field.original_value)
                attr_name = self._ADDITIONAL_TRANSPORT_EXPENSES_SORT_MAP[original]
                reverse = sort_field.is_descending or False
                sorted_expenses.sort(key=lambda item, name=attr_name: getattr(item, name), reverse=reverse)
            return sorted_expenses

        def _paginate(
            expenses: list[AdditionalTransportExpenseRepoDTO],
            pagination: PageSizePagination,
        ) -> list[AdditionalTransportExpenseRepoDTO]:
            start = pagination.size * (pagination.page - 1)
            return expenses[start : start + pagination.size]

        expenses = self.additional_transport_expenses_by_parent.get(input.parent_id, [])
        search_value = input.search_str.lower() if input.search_str else None
        filtered = [expense for expense in expenses if not search_value or search_value in expense.name.lower()]
        sorted_expenses = _sort(filtered, input.sort_fields)
        total_count = len(sorted_expenses)
        paginated = _paginate(sorted_expenses, input.pagination)

        return GetAdditionalTransportExpensesRepoOutput(
            total_count=total_count,
            additional_transport_expenses=tuple(paginated),
        )

    async def get_additional_transport_expense(
        self,
        *,
        input: GetAdditionalTransportExpenseRepoInput,
    ) -> GetAdditionalTransportExpenseRepoOutput:
        details_dto = next(
            (dto for dto in self.additional_transport_expenses_details if dto.id == input.id),
            None,
        )
        if not details_dto:
            raise NotFoundException(
                message=f'Доп расходы по транспорту id={input.id} не найдены',
                code='ADDITIONAL_TRANSPORT_EXPENSES_NOT_FOUND',
            )

        return details_dto
