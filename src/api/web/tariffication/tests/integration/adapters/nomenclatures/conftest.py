from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.web.tariffication.application.actions.get_nomenclatures.query import NomenclatureSortingEnum
from src.api.web.tariffication.application.repo_dto.nomenclatures import GetNomenclaturesRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import Nomenclature, NomenclatureParent


@pytest.fixture
def create_nomenclature_parent(db_session: AsyncSession):
    async def _factory(
        *,
        name: str,
        nested_depth: int,
        parent_id: int | None = None,
        is_archived: bool = False,
    ) -> NomenclatureParent:
        obj = NomenclatureParent(
            name=name,
            nested_depth=nested_depth,
            parent_id=parent_id,
            guid=uuid4(),
            is_archived=is_archived,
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
def get_nomenclatures_repo_input():
    def _factory(
        *,
        parent_id: int | None = None,
        search_str: str | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: list[NomenclatureSortingEnum] | None = None,
    ) -> GetNomenclaturesRepoInput:
        return GetNomenclaturesRepoInput(
            parent_id=parent_id,
            search_str=search_str,
            pagination=PageSizePagination(page=page, size=size),
            sort_fields=sort_fields,
        )

    return _factory
