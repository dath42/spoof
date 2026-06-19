import datetime as dt
from decimal import Decimal

from pydantic import Field

from src.api.web.tariffication.common_enums import DeliveryRulesEnum, GrossWeightEnum
from src.api.web.tariffication.common_schemas import PeriodSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


class DirectionPriceSchema(BaseSchema):
    amount: Decimal = Field(description='Стоимость', json_schema_extra={'example': Decimal('100000')})
    date: dt.date = Field(description='Дата', json_schema_extra={'example': dt.date.today()})


class GrossWeightSchema(BaseSchema):
    gross_weight: GrossWeightEnum = Field(
        description='Вес брутто', json_schema_extra={'example': GrossWeightEnum.UP_TO_5_TONS}
    )
    delivery_prices: list[DirectionPriceSchema] = Field(description='Стоимости по направлениям')


class ProductGroupSchema(BaseSchema):
    name: str = Field(description='Название', json_schema_extra={'example': 'Монтажная пена'})
    gross_weights: list[GrossWeightSchema] = Field(description='Веса брутто')


class DeliveryRuleSchema(BaseSchema):
    type: DeliveryRulesEnum = Field(description='Тип', json_schema_extra={'example': DeliveryRulesEnum.DEFAULT})
    product_groups: list[ProductGroupSchema] = Field(description='Группы товаров')


class UnloadingPlaceSchema(BaseSchema):
    name: str = Field(description='Название', json_schema_extra={'example': 'Чудово'})
    delivery_rules: list[DeliveryRuleSchema] = Field(description='Варианты правил доставки')


class LoadingPlaceSchema(BaseSchema):
    name: str = Field(description='Название', json_schema_extra={'example': 'Рязань'})
    unloading_places: list[UnloadingPlaceSchema] = Field(description='Места разгрузки')


class GetReportResponse(OutputSchema):
    """Схема ответа на запрос формирования отчета по тарифам"""

    loading_places: list[LoadingPlaceSchema] = Field(description='Места погрузки')
    period: PeriodSchema = Field(description='Период отчета')
