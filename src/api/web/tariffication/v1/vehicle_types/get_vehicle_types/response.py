from decimal import Decimal

from pydantic import Field

from src.api.web.tariffication.common_enums import BodyTypeEnum, LoadCapacityTypeEnum
from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


class VehicleTypeSchema(BaseSchema):
    """Схема "Вид транспортных средств"."""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование', json_schema_extra={'example': '5т тент 90м3'})
    body_type: BodyTypeEnum = Field(description='Тип кузова', json_schema_extra={'example': BodyTypeEnum.CURTAIN})
    volume: Decimal = Field(description='Объем', json_schema_extra={'example': Decimal('100')})
    lifting_capacity: Decimal = Field(description='Грузоподъемность', json_schema_extra={'example': Decimal('100')})
    is_delivery_allowed: bool = Field(description='Разрешен для доставки')
    is_pickup_allowed: bool = Field(description='Разрешен для самовывоза')
    is_eshop_allowed: bool = Field(description='Разрешен в интернет магазине')
    load_capacity_type: LoadCapacityTypeEnum = Field(
        description='Тип грузоподъемности', json_schema_extra={'example': LoadCapacityTypeEnum.TO_1_5_TONS}
    )


class GetVehicleTypesResponse(OutputSchema):
    """Ответ получения словаря "Виды транспортных средств"."""

    auto: list[VehicleTypeSchema] = Field(description='Автомобиль')
    container: list[VehicleTypeSchema] = Field(description='Контейнеры')
    carriage: list[VehicleTypeSchema] = Field(description='Вагоны')
