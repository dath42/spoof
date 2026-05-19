from pydantic import Field

from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.api.web.tariffication.common_schemas import NomenclatureSchema, ParentSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema


class GetAdditionalTransportExpenseSchema(IDSchema, OutputSchema):
    """Детальная информация по дополнительным расходам на транспорт."""

    name: str = Field(description='Название', json_schema_extra={'example': 'Доп. расход'})
    parent: ParentSchema = Field(description='Родитель')
    nomenclature: NomenclatureSchema = Field(description='Номенклатура')
    is_delivery_rate: bool = Field(description='Признак тарифа доставки', json_schema_extra={'example': True})
    vehicle_type: VehicleTypeEnum = Field(description='Вид ТС', json_schema_extra={'example': VehicleTypeEnum.VEHICLE})
    is_archived: bool = Field(description='Признак архивности')
