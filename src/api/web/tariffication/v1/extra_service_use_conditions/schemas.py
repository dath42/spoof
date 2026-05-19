import datetime as dt

from pydantic import Field

from src.api.web.tariffication.common_enums import (
    ExtraServiceCountTypeEnum,
    FieldTypeEnum,
    FilterTypeEnum,
    PartnerTypeEnum,
)
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema


class ExtraServicesUseConditionFilterSchema(BaseSchema):
    """Дополнительный фильтр условия применения дополнительных услуг"""

    filter_type: FilterTypeEnum = Field(
        description='Тип фильтрации', json_schema_extra={'example': FilterTypeEnum.EQUAL}
    )
    field_type: FieldTypeEnum = Field(description='Тип поля', json_schema_extra={'example': FieldTypeEnum.DATE})
    value: str | dt.datetime | int | bool | list[str] | list[dt.datetime] | list[int] = Field(
        description='Значение поля. (Может быть любым из перечисленных типов)',
        json_schema_extra={'example': dt.datetime.now()},
    )


class ExtraServicesUseConditionPayloadSchema(ParentIDSchema, BaseSchema):
    """Общие поля тела запроса для создания и обновления условия применения дополнительных услуг"""

    name: str = Field(description='Название', json_schema_extra={'example': 'Название'}, min_length=1)
    partner_type: PartnerTypeEnum = Field(
        description='Тип контрагента', json_schema_extra={'example': PartnerTypeEnum.CUSTOMER}
    )
    extra_services_count_type: ExtraServiceCountTypeEnum = Field(
        description='Тип количества добавляемых услуг',
        json_schema_extra={'example': ExtraServiceCountTypeEnum.EQUAL_CHECKPOINTS_COUNT},
    )
    extra_services_count: int | None = Field(
        default=None, description='Количество добавляемых услуг', json_schema_extra={'example': 5}
    )
    is_all_document_data_required: bool = Field(description='Должно выполняться для всех данных документа')
    cargo_owners_count_for_apply: int = Field(
        description='Применяется при количестве грузополучателей больше или равном', json_schema_extra={'example': 5}
    )
    is_applied_when_count_checkpoints: bool = Field(
        description='Применяется когда исходное количество КПП не равно количеству КПП с выполненным условием',
    )
    is_applied_when_not_included_customer: bool | None = Field(
        default=None, description='Применяется при отсутствии в заказе покупателя'
    )
    filters: list[ExtraServicesUseConditionFilterSchema] = Field(
        description='Дополнительные фильтры условий применения'
    )
