from enum import StrEnum

import sqlalchemy as sa


# Общая типизация колонки для Decimal
DecimalType = sa.Numeric(precision=12, scale=2)

# Общая типизация колонки для координат
CoordinateType = sa.String(14)


# Общая типизация колонки для StrEnum
def EnumType(enum: type[StrEnum]) -> sa.String:
    return sa.String(length=max(len(item.value) for item in enum))
