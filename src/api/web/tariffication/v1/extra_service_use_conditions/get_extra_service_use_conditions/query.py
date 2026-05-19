from pydantic import Field

from src.api.web.tariffication.common_enums import PartnerTypeEnum
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema


class GetExtraServicesUseConditionsInputQuery(PaginationSchema, ParentIDSchema, InputQuery):
    search_str: str | None = Field(default=None, description='Строка поиска', json_schema_extra={'example': 'Поиск'})
    partner_type: PartnerTypeEnum | None = Field(
        default=None,
        description='Фильтрация по типу контрагента',
        json_schema_extra={'example': PartnerTypeEnum.CUSTOMER},
    )
    is_archived: bool | None = Field(description='Признак архивности', default=None)
