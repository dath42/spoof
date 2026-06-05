from decimal import Decimal

from pydantic import Field

from src.api.web.tariffication.common_enums import PartnerTypeEnum, StatusEnum
from src.api.web.tariffication.common_schemas import LoadingPlaceSchema, PeriodSchema, ResponsiblePersonSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.shared_kernel.domain.finance.vat import VATEnum


class ExtraServicesRateTypeSchema(IDSchema):
    """Схема вида Тарифа дополнительных услуг"""

    name: str = Field(description='Название', json_schema_extra={'example': 'Груз'})


class CartographicPolygonRefSchema(IDSchema):
    """Схема картографического полигона"""

    name: str = Field(description='Название', json_schema_extra={'example': 'МКАД'})


class ExtraServicesUseConditionRefSchema(IDSchema):
    """Схема условия применения дополнительных услуг"""

    name: str = Field(description='Название', json_schema_extra={'example': 'Контейнер дополнительное место'})


class DirectionConditionSchema(IDSchema):
    loading_place: LoadingPlaceSchema = Field(description='Место погрузки')
    extra_services_rate_type: ExtraServicesRateTypeSchema = Field(description='Вид тарифа дополнительных услуг')
    sum: Decimal = Field(description='Сумма', json_schema_extra={'example': Decimal('322.52')})
    vat: VATEnum = Field(description='НДС', json_schema_extra={'example': VATEnum.VAT_22_PERCENT})
    cartographic_polygon: CartographicPolygonRefSchema | None = Field(
        description='Картографический полигон',
        default=None,
    )
    extra_services_use_condition: ExtraServicesUseConditionRefSchema = Field(
        description='Условие применения дополнительных услуг',
    )


class GetExtraServicesRateResponse(IDSchema, OutputSchema):
    """Схема ответа на запрос получения Тарифа дополнительных услуг."""

    status: StatusEnum = Field(description='Статус', json_schema_extra={'example': StatusEnum.ACTIVE})
    period: PeriodSchema = Field(description='Период')
    partner_type: PartnerTypeEnum = Field(
        description='Тип контрагента', json_schema_extra={'example': PartnerTypeEnum.EXPEDITOR}
    )
    currency: CurrencyEnum = Field(description='Валюта', json_schema_extra={'example': CurrencyEnum.RUB})
    comment: str | None = Field(description='Комментарий', json_schema_extra={'example': 'Комментарий'})
    responsible_person: ResponsiblePersonSchema = Field(description='Ответственное лицо')
    direction_conditions: list[DirectionConditionSchema] = Field(description='Условия по направлениям')
