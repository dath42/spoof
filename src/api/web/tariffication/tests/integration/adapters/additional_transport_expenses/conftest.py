import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.tariffication.adapters.db.models.extra_services_rates import AdditionalTransportExpenseParent


@pytest.fixture
def create_additional_transport_expense_parent(db_session: AsyncSession):
    async def _factory(
        name: str,
        nested_depth: int,
        parent_id: int | None = None,
    ) -> AdditionalTransportExpenseParent:
        obj = AdditionalTransportExpenseParent(
            name=name,
            nested_depth=nested_depth,
            parent_id=parent_id,
        )
        db_session.add(obj)
        await db_session.flush([obj])
        return obj

    return _factory
