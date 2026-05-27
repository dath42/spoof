from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy import BigInteger, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql.selectable import GenerativeSelect

from src.shared_kernel.adapters.paginator import alchemy_distinct_paginator, alchemy_paginator
from src.shared_kernel.application.dto import PaginationResultDTO
from src.shared_kernel.application.pagination import PageSizePagination


class _PaginatorTestBase(DeclarativeBase):
    pass


class PaginatorTestModel(_PaginatorTestBase):
    """
    Тестовая модель для проверки пагинации.
    Информация об этой модели не попадает в метаданные базового класса, поэтому модель в миграциях не участвует.
    """

    __tablename__ = 'paginator_test_model'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)


class TestAlchemyPaginator:
    def test_alchemy_paginator__proper_call_with_generative_select__correct_expression_returned(self):
        # arrange
        stmt = select(PaginatorTestModel)
        pagination = PageSizePagination(page=2, size=5)
        expected_stmt = stmt.offset(5).limit(5)

        # act
        paginated_stmt = alchemy_paginator(stmt, pagination)

        # assert
        assert isinstance(paginated_stmt, GenerativeSelect)
        assert paginated_stmt.compare(expected_stmt)

    def test_alchemy_paginator__proper_call_with_model_instances_list__correct_slice_returned(self):
        # arrange
        instances = [PaginatorTestModel(id=instance_id) for instance_id in range(1, 16)]
        pagination = PageSizePagination(page=3, size=4)

        # act
        paginated_instances = alchemy_paginator(instances, pagination)

        # assert
        assert len(paginated_instances) == 4
        assert [instance.id for instance in paginated_instances] == [9, 10, 11, 12]


class TestAlchemyDistinctPaginator:
    @pytest.mark.asyncio
    async def test_alchemy_distinct_paginator__proper_call__correct_data_returned(self):
        # arrange
        stmt = select(PaginatorTestModel)
        pagination = PageSizePagination(page=1, size=3)
        instance_ids_from_db = [1, 1, 2, 2, 3, 3, 4, 4, 5]

        mock_session = AsyncMock()
        mock_session.scalars = AsyncMock(return_value=instance_ids_from_db)

        # act
        with patch('src.shared_kernel.adapters.paginator.get_session', return_value=mock_session):
            pagination_result = await alchemy_distinct_paginator(PaginatorTestModel, stmt, pagination)

        # assert
        assert isinstance(pagination_result, PaginationResultDTO)
        assert pagination_result.id_list == [1, 2, 3]
        assert pagination_result.total_count == 5
        mock_session.scalars.assert_awaited_once()
