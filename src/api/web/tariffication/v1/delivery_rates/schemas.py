from decimal import Decimal

from pydantic import Field

from src.api.web.tariffication.common_enums import GrossWeightEnum
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.domain.finance.vat import VATEnum


class DirectionCostSchema(BaseSchema):
    region_id: int | None = Field(
        description='Регион погрузки', json_schema_extra={'example': 123}, default=None, alias='regionID'
    )
    railway_station_id: int | None = Field(
        description='ЖД станция погрузки', json_schema_extra={'example': 123}, default=None, alias='railwayStationID'
    )
    product_group_ids: list[int] = Field(
        description='Группы товаров', json_schema_extra={'example': [123]}, default=[], alias='productGroupIDs'
    )
    customer_delivery_cost: Decimal = Field(
        description='Стоимость покупателя (макс. стоимость)',
        json_schema_extra={'example': Decimal('322.52')},
        decimal_places=2,
        ge=0,
    )
    expeditor_delivery_cost: Decimal = Field(
        description='Стоимость перевозчика',
        json_schema_extra={'example': Decimal('322.52')},
        decimal_places=2,
        ge=0,
    )
    vat: VATEnum = Field(description='НДС', json_schema_extra={'example': VATEnum.VAT_22_PERCENT})
    gross_weight: GrossWeightEnum = Field(
        description='Вес брутто', json_schema_extra={'example': GrossWeightEnum.UP_TO_5_TONS}
    )
    vehicle_type_ids: list[int] = Field(
        description='Виды ТС',
        json_schema_extra={'example': [123]},
        min_length=1,
        alias='vehicleTypeIDs',
    )
    search_time: Decimal = Field(
        description='Время поиска (в часах)', json_schema_extra={'example': Decimal('1.5')}, decimal_places=2, ge=0
    )
    delivery_time: Decimal = Field(
        description='Время доставки (в часах)', json_schema_extra={'example': Decimal('2.5')}, decimal_places=2, ge=0
    )


class ProductGroupSchema(BaseSchema):
    """Схема группы товаров"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})
    name: str = Field(description='Название группы товаров', json_schema_extra={'example': 'XPS'})
