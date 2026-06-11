from pydantic import Field

from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema


class AdditionalTransportExpensePayloadSchema(ParentIDSchema, BaseSchema):
    """Общие поля тела запроса для создания и обновления дополнительных расходов на транспорт."""

    name: str = Field(description='Название', json_schema_extra={'example': 'Доп. расход'}, min_length=1)
    nomenclature_id: int | None = Field(
        description='Идентификатор номенклатуры',
        json_schema_extra={'example': 456},
        gt=0,
        default=None,
    )
    is_delivery_rate: bool | None = Field(
        description='Признак тарифа доставки',
        json_schema_extra={'example': True},
        default=None,
    )
    vehicle_type: VehicleTypeEnum = Field(description='Вид ТС', json_schema_extra={'example': VehicleTypeEnum.AUTO})
