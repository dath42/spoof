from __future__ import annotations

from decimal import Decimal

from pydantic import Field

from src.api.web.tariffication.application.actions.get_vehicle_types.result import (
    GetVehicleTypesResult,
    VehicleTypeResultDTO,
)
from src.api.web.tariffication.common_enums import BodyTypeEnum, LoadCapacityTypeEnum
from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


class VehicleTypeSchema(BaseSchema):
    """Схема "Вид транспортных средств"."""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование', json_schema_extra={'example': '5т тент 90м3'})
    body_type: BodyTypeEnum = Field(description='Тип кузова', json_schema_extra={'example': BodyTypeEnum.CURTAIN})
    volume: Decimal = Field(description='Объем', json_schema_extra={'example': Decimal('100')})
    volume_uom: str = Field(description='Единица измерения объема', json_schema_extra={'example': 'м3'})
    lifting_capacity: Decimal = Field(description='Грузоподъемность', json_schema_extra={'example': Decimal('100')})
    lifting_capacity_uom: str = Field(
        description='Единица измерения грузоподъемности',
        json_schema_extra={'example': 'т'},
    )
    is_delivery_allowed: bool = Field(description='Разрешен для доставки')
    is_pickup_allowed: bool = Field(description='Разрешен для самовывоза')
    is_manipulator: bool = Field(description='Манипулятор')
    load_capacity_type: LoadCapacityTypeEnum = Field(
        description='Тип грузоподъемности', json_schema_extra={'example': LoadCapacityTypeEnum.TO_1_5_TONS}
    )


class GetVehicleTypesResponse(OutputSchema):
    """Ответ получения словаря "Виды транспортных средств"."""

    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})
    vehicle_types: list[VehicleTypeSchema] = Field(description='Виды транспортных средств')

    @classmethod
    def from_result(cls, dto: GetVehicleTypesResult) -> GetVehicleTypesResponse:
        return GetVehicleTypesResponse(
            total_count=dto.total_count,
            vehicle_types=[cls._map_vehicle_type(vehicle_type) for vehicle_type in dto.vehicle_types],
        )

    @classmethod
    def _map_vehicle_type(cls, vehicle_type: VehicleTypeResultDTO) -> VehicleTypeSchema:
        return VehicleTypeSchema(
            id=vehicle_type.id,
            name=vehicle_type.name,
            body_type=vehicle_type.body_type,
            volume=vehicle_type.volume,
            volume_uom=vehicle_type.volume_uom,
            lifting_capacity=vehicle_type.lifting_capacity,
            lifting_capacity_uom=vehicle_type.lifting_capacity_uom,
            is_delivery_allowed=vehicle_type.is_delivery_allowed,
            is_pickup_allowed=vehicle_type.is_pickup_allowed,
            is_manipulator=vehicle_type.is_manipulator,
            load_capacity_type=vehicle_type.load_capacity_type,
        )
