import pytest
from sqlalchemy.sql import operators
from sqlalchemy.sql.elements import UnaryExpression

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.adapters.enums import SortingEnum
from src.shared_kernel.adapters.sorter import alchemy_sorter


class SortingTestingEnum(SortingEnum):
    SORTING_FIELD_1 = 'SORTING_FIELD_1'
    SORTING_FIELD_2 = 'SORTING_FIELD_2'


MAP_FIELD_ENUM_TO_FIELD_NAME = {
    SortingTestingEnum.SORTING_FIELD_1: Base.id,
    SortingTestingEnum.SORTING_FIELD_2: Base.created_at,
}


class TestAlchemySorter:
    def test_alchemy_sorter__proper_call_with_default_sorting_fields__sort_fields_returned(self):
        # arrange
        enum_field_1 = SortingTestingEnum.SORTING_FIELD_1
        enum_field_2 = SortingTestingEnum.SORTING_FIELD_2

        # act
        db_sorting_fields = alchemy_sorter(
            sort_fields=[enum_field_1, enum_field_2],
            map_field_enum_to_field_name=MAP_FIELD_ENUM_TO_FIELD_NAME,
        )

        # assert
        assert len(db_sorting_fields) == 2
        assert all(isinstance(db_sorting_filed, UnaryExpression) for db_sorting_filed in db_sorting_fields)

        self._assert_sorting_expression(db_sorting_fields[0], enum_field_1, Base.id)
        self._assert_sorting_expression(db_sorting_fields[1], enum_field_2, Base.created_at)

    @pytest.mark.parametrize(
        ('sorting_field_1', 'sorting_field_2'),
        [
            ('SORTING_FIELD_1_NULLS_LAST', 'SORTING_FIELD_2_NULLS_LAST'),
            ('SORTING_FIELD_1_NULLS_FIRST', 'SORTING_FIELD_2_NULLS_FIRST'),
            ('SORTING_FIELD_1_ASC', 'SORTING_FIELD_2_ASC'),
            ('SORTING_FIELD_1_ASC_NULLS_LAST', 'SORTING_FIELD_2_ASC_NULLS_LAST'),
            ('SORTING_FIELD_1_ASC_NULLS_FIRST', 'SORTING_FIELD_2_ASC_NULLS_FIRST'),
            ('SORTING_FIELD_1_DESC', 'SORTING_FIELD_2_DESC'),
            ('SORTING_FIELD_1_DESC_NULLS_LAST', 'SORTING_FIELD_2_DESC_NULLS_LAST'),
            ('SORTING_FIELD_1_DESC_NULLS_FIRST', 'SORTING_FIELD_2_DESC_NULLS_FIRST'),
        ],
    )
    def test_alchemy_sorter__proper_call_with_modified_sorting_fields__sort_fields_returned(
        self,
        sorting_field_1,
        sorting_field_2,
    ):
        # arrange
        enum_field_1 = SortingTestingEnum[sorting_field_1]
        enum_field_2 = SortingTestingEnum[sorting_field_2]

        # act
        db_sorting_fields = alchemy_sorter(
            sort_fields=[enum_field_1, enum_field_2],
            map_field_enum_to_field_name=MAP_FIELD_ENUM_TO_FIELD_NAME,
        )

        # assert
        assert len(db_sorting_fields) == 2
        assert all(isinstance(db_sorting_filed, UnaryExpression) for db_sorting_filed in db_sorting_fields)

        self._assert_sorting_expression(db_sorting_fields[0], enum_field_1, Base.id)
        self._assert_sorting_expression(db_sorting_fields[1], enum_field_2, Base.created_at)

    def _assert_sorting_expression(
        self,
        db_sorting_field: UnaryExpression,
        enum_field: SortingTestingEnum,
        column,
    ) -> None:
        expected_expr = column.desc() if (enum_field.is_descending or False) else column.asc()
        if enum_field.nulls_last is True:
            expected_expr = expected_expr.nulls_last()
        elif enum_field.nulls_last is False:
            expected_expr = expected_expr.nulls_first()

        assert db_sorting_field.compare(expected_expr)
        assert self._is_descending(db_sorting_field) is (enum_field.is_descending or False)
        assert (db_sorting_field.modifier == operators.nulls_last_op) is (enum_field.nulls_last is True)
        assert (db_sorting_field.modifier == operators.nulls_first_op) is (enum_field.nulls_last is False)

    @staticmethod
    def _is_descending(sort_expr: UnaryExpression) -> bool:
        expr = sort_expr

        # в случае наличия внешних модификаторов NULLS FIRST / NULLS LAST -
        # отбрасываем их, спускаясь до нужного модификатора направления сортировки
        while expr.modifier in (operators.nulls_first_op, operators.nulls_last_op):
            expr = expr.element

        return expr.modifier == operators.desc_op
