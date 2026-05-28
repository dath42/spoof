from __future__ import annotations

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from sqlalchemy.orm import InstrumentedAttribute
    from sqlalchemy.sql.elements import UnaryExpression

    from src.shared_kernel.adapters.enums import SortingEnum


class AlchemySorter:
    """Реализация сортировщика для запросов через SQLAlchemy ORM."""

    def __call__(
        self,
        sort_fields: list[SortingEnum] | None,
        map_field_enum_to_field_name: dict[SortingEnum, InstrumentedAttribute],
    ) -> list[UnaryExpression]:
        sorting_expression: list[UnaryExpression] = []
        if not sort_fields:
            return sorting_expression

        for field in sort_fields:
            original = type(field)(field.original_value)
            column = map_field_enum_to_field_name[original]
            expr = column.desc() if (field.is_descending or False) else column.asc()
            if field.nulls_last is True:
                expr = expr.nulls_last()
            elif field.nulls_last is False:
                expr = expr.nulls_first()
            sorting_expression.append(expr)

        return sorting_expression


alchemy_sorter = AlchemySorter()
