from pydantic import Field

from src.api.web.tariffication.common_enums import PartnerTypeEnum
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema


class ExtraServicesUseConditionSchema(IDSchema, BaseSchema):
    name: str = Field(description='Наименование', json_schema_extra={'example': '2 места погрузки'})
    partner_type: PartnerTypeEnum = Field(
        description='Тип контрагента', json_schema_extra={'example': PartnerTypeEnum.CUSTOMER}
    )
    is_archived: bool = Field(description='Признак архивности')


class GetExtraServicesUseConditionsResponse(OutputSchema):
    """Схема ответа списка условий применения доп услуг"""

    extra_services_use_conditions: list[ExtraServicesUseConditionSchema] = Field(
        description='Список условий применения дополнительных услуг',
    )
    total_count: int = Field(description='Общее количество')
