import datetime as dt

from pydantic import Field

from src.api.web.tariffication.common_enums import PartnerTypeEnum, StatusEnum
from src.api.web.tariffication.common_schemas import PeriodSchema, ResponsiblePersonSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema
from src.shared_kernel.domain.finance.currency import CurrencyEnum


class ExtraServicesRateSchema(IDSchema):
    status: StatusEnum = Field(description='Статус', json_schema_extra={'example': StatusEnum.ACTIVE})
    created_at: dt.datetime = Field(description='Дата создания', json_schema_extra={'example': dt.datetime.now()})
    partner_type: PartnerTypeEnum = Field(
        description='Контрагент', json_schema_extra={'example': PartnerTypeEnum.EXPEDITOR}
    )
    currency: CurrencyEnum = Field(description='Валюта', json_schema_extra={'example': CurrencyEnum.RUB})
    period: PeriodSchema = Field(description='Период')
    comment: str | None = Field(description='Комментарий', default=None, json_schema_extra={'example': 'Комментарий'})
    responsible_person: ResponsiblePersonSchema = Field(description='Ответственное лицо')
    is_currency_conversion_enabled: bool = Field(description='Разрешен пересчет в другую валюту')
    is_vat_included: bool = Field(description='Включает НДС')
    is_vat_considered: bool = Field(description='Учитывать НДС')


class GetExtraServicesRatesResponse(OutputSchema):
    """Схема ответа на запрос получения списка Тарифов дополнительных услуг."""

    extra_services_rates: list[ExtraServicesRateSchema] = Field(description='Список тарифов дополнительных услуг')
    total_count: int = Field(description='Общее количество')
