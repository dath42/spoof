import datetime as dt

from pydantic import Field

from src.api.web.tariffication.common_enums import DeliveryRulesEnum
from src.shared_kernel.adapters.schemas.base import InputQuery


class GetReportInputQuery(InputQuery):
    """Параметры запроса отчёта по тарифам."""

    loading_place_ids: list[int] = Field(
        ...,
        description='Идентификаторы мест погрузки',
        json_schema_extra={'example': [1, 2]},
    )
    delivery_place_ids: list[int] = Field(
        ...,
        description='Идентификаторы мест доставки',
        json_schema_extra={'example': [10, 20]},
    )
    period_start_at: dt.date = Field(
        ...,
        description='Дата начала периода отчёта',
        json_schema_extra={'example': dt.date.today()},
    )
    vehicle_type_ids: list[int] | None = Field(
        default=None,
        description='Идентификаторы видов транспортных средств',
        json_schema_extra={'example': [1]},
    )
    gross_weights: list[int] | None = Field(
        default=None,
        description='Значения веса брутто',
        json_schema_extra={'example': [5, 10]},
    )
    delivery_rule_variants: list[DeliveryRulesEnum] | None = Field(
        default=None,
        description='Варианты правил доставки',
        json_schema_extra={'example': [DeliveryRulesEnum.DEFAULT, DeliveryRulesEnum.ESHOP]},
    )
    product_group_ids: list[int] | None = Field(
        default=None,
        description='Идентификаторы групп товаров',
        json_schema_extra={'example': [100, 200]},
    )
