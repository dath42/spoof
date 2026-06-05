from typing import ClassVar

from sqlalchemy import func as sa_func
from sqlalchemy import select
from sqlalchemy.orm.attributes import InstrumentedAttribute

from src.api.web.tariffication.application.actions.get_nomenclatures.query import NomenclatureSortingEnum
from src.api.web.tariffication.application.repo_dto.nomenclatures import (
    GetNomenclatureParentsRepoOutput,
    GetNomenclaturesRepoInput,
    GetNomenclaturesRepoOutput,
    NomenclatureRepoDTO,
    NomenclaturesParentRepoDTO,
)
from src.api.web.tariffication.application.repositories.nomenclatures import NomenclaturesForReadAbstractRepo
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import Nomenclature, NomenclatureParent


class NomenclaturesForReadAlchemyRepo(NomenclaturesForReadAbstractRepo, AlchemyBaseRepo):
    _NOMENCLATURES_SORT_MAP: ClassVar[dict[NomenclatureSortingEnum, InstrumentedAttribute]] = {
        NomenclatureSortingEnum.ID: Nomenclature.id,
        NomenclatureSortingEnum.NAME: Nomenclature.name,
        NomenclatureSortingEnum.CODE: Nomenclature.id,
    }

    async def get_nomenclature_parents(self) -> GetNomenclatureParentsRepoOutput:
        async with self.session_manager.use_session() as session:
            repo_parent_rows = (
                await session.execute(
                    select(
                        NomenclatureParent.id,
                        NomenclatureParent.name,
                        NomenclatureParent.parent_id,
                    ).order_by(
                        NomenclatureParent.nested_depth.asc(),
                    )
                )
            ).all()

        all_parents = {}
        top_level_parents = []
        for repo_parent_row in repo_parent_rows:
            parent = NomenclaturesParentRepoDTO(id=repo_parent_row.id, name=repo_parent_row.name, children=[])
            all_parents[repo_parent_row.id] = parent

            if repo_parent_row.parent_id:
                all_parents[repo_parent_row.parent_id].children.append(parent)
            else:
                top_level_parents.append(parent)

        return GetNomenclatureParentsRepoOutput(parents=top_level_parents)

    async def get_nomenclatures(self, *, input: GetNomenclaturesRepoInput) -> GetNomenclaturesRepoOutput:
        base_stmt = select(
            Nomenclature.id,
            Nomenclature.name,
        ).where(
            Nomenclature.parent_id == input.parent_id,
            Nomenclature.is_archived.is_(False),
        )
        if input.search_str:
            base_stmt = base_stmt.where(Nomenclature.name.icontains(input.search_str, autoescape=True))

        sort_expressions = alchemy_sorter(
            sort_fields=input.sort_fields,
            map_field_enum_to_field_name=self._NOMENCLATURES_SORT_MAP,
        )
        if not sort_expressions:
            sort_expressions = [Nomenclature.created_at.desc()]

        paginated_stmt = alchemy_paginator(stmt=base_stmt.order_by(*sort_expressions), pagination=input.pagination)

        async with self.session_manager.use_session() as session:
            result_rows = (await session.execute(paginated_stmt)).all()
            total_count_rows = await session.scalar(select(sa_func.count()).select_from(base_stmt.subquery()))

        return GetNomenclaturesRepoOutput(
            total_count=total_count_rows,
            nomenclatures=[
                NomenclatureRepoDTO(
                    id=repo_result_row.id,
                    name=repo_result_row.name,
                    code=str(repo_result_row.id),
                )
                for repo_result_row in result_rows
            ],
        )


class NomenclaturesForReadInMemoryRepo(NomenclaturesForReadAbstractRepo):
    _NOMENCLATURES_SORT_MAP: ClassVar[dict[NomenclatureSortingEnum, str]] = {
        NomenclatureSortingEnum.ID: 'id',
        NomenclatureSortingEnum.NAME: 'name',
        NomenclatureSortingEnum.CODE: 'id',
    }

    def __init__(self):
        super().__init__()
        self.nomenclature_parents: list[NomenclaturesParentRepoDTO] = []
        self.nomenclatures_by_parent: dict[int | None, list[NomenclatureRepoDTO]] = {}

    async def get_nomenclature_parents(self) -> GetNomenclatureParentsRepoOutput:
        return GetNomenclatureParentsRepoOutput(parents=self.nomenclature_parents)

    async def get_nomenclatures(self, *, input: GetNomenclaturesRepoInput) -> GetNomenclaturesRepoOutput:
        def _sort(
            nomenclatures: list[NomenclatureRepoDTO],
            sort_fields: list[NomenclatureSortingEnum] | None,
        ) -> list[NomenclatureRepoDTO]:
            if not sort_fields:
                return sorted(nomenclatures, key=lambda item: item.id)

            sorted_nomenclatures = list(nomenclatures)
            for sort_field in reversed(sort_fields):
                original = type(sort_field)(sort_field.original_value)
                attr_name = self._NOMENCLATURES_SORT_MAP[original]
                reverse = sort_field.is_descending or False
                sorted_nomenclatures.sort(key=lambda item, name=attr_name: getattr(item, name), reverse=reverse)
            return sorted_nomenclatures

        def _paginate(
            nomenclatures: list[NomenclatureRepoDTO],
            pagination: PageSizePagination,
        ) -> list[NomenclatureRepoDTO]:
            start = pagination.size * (pagination.page - 1)
            return nomenclatures[start : start + pagination.size]

        nomenclatures = self.nomenclatures_by_parent.get(input.parent_id, [])
        search_value = input.search_str.lower() if input.search_str else None
        filtered = [
            nomenclature
            for nomenclature in nomenclatures
            if not search_value or search_value in nomenclature.name.lower()
        ]
        sorted_nomenclatures = _sort(filtered, input.sort_fields)
        total_count = len(sorted_nomenclatures)
        paginated = _paginate(sorted_nomenclatures, input.pagination)

        return GetNomenclaturesRepoOutput(
            total_count=total_count,
            nomenclatures=paginated,
        )
