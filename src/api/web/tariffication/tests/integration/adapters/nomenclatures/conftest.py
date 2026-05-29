from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.tariffication.adapters.db.models.reference_books import NomenclatureParent


@pytest.fixture
def create_nomenclature_parent(db_session: AsyncSession):
    async def _factory(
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
