from decimal import Decimal

from pydantic import Field

from src.api.web.tariffication.common_enums import PartnerTypeEnum
from src.api.web.tariffication.common_schemas import PeriodSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema, InputSchema
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.shared_kernel.domain.finance.vat import VATEnum


class DirectionConditionSchema(BaseSchema):
    loading_region_id: int = Field(description='Регион погрузки', json_schema_extra={'example': 123})
    additional_transport_expense_id: int | None = Field(
        description='Услуга', json_schema_extra={'example': 123}, alias='additionalTransportExpenseID', default=None
    )
    nomenclature_id: int = Field(description='Идентификатор номенклатуры', json_schema_extra={'example': 456}, gt=0)
    sum: Decimal = Field(description='Сумма', json_schema_extra={'example': Decimal('322.52')})
    vat: VATEnum = Field(description='НДС', json_schema_extra={'example': VATEnum.VAT_22_PERCENT})
    cartographic_polygon_id: int | None = Field(
        description='Картографический полигон', default=None, json_schema_extra={'example': 123}
    )
    extra_services_use_condition_id: int = Field(
        description='Условие применения дополнительных услуг',
        json_schema_extra={'example': 123},
    )


class CreateExtraServicesRateRequest(InputSchema):
    """Схема создания Тарифа дополнительных услуг."""

    period: PeriodSchema = Field(description='Период')
    partner_type: PartnerTypeEnum = Field(
        description='Тип контрагент', json_schema_extra={'example': PartnerTypeEnum.EXPEDITOR}
    )
    currency: CurrencyEnum = Field(description='Валюта', json_schema_extra={'example': CurrencyEnum.RUB})
    direction_conditions: list[DirectionConditionSchema] = Field(description='Условия по направлениям')
