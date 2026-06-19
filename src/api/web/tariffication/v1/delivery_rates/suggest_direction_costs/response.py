from decimal import Decimal
from typing import Self

from pydantic import Field

from src.api.web.tariffication.application.actions.suggest_direction_costs.result import SuggestDirectionCostsResult
from src.api.web.tariffication.common_enums import GrossWeightEnum, LoadingPlaceTypesEnum
from src.api.web.tariffication.common_schemas import LoadingPlaceSchema
from src.api.web.tariffication.v1.delivery_rates.enums import DOMAIN_TO_API_VAT
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rate.response import VehicleTypeSchema
from src.api.web.tariffication.v1.delivery_rates.schemas import ProductGroupSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema
from src.shared_kernel.domain.finance.vat import VATEnum


class DirectionCostSchema(IDSchema, BaseSchema):
    """Стоимость по направлению"""

    loading_place: LoadingPlaceSchema = Field(
        description='Направление',
        json_schema_extra={
            'example': {
                'ID': 123,
                'name': 'Склад Выборг, Рязань',
                'type': LoadingPlaceTypesEnum.REGION,
            },
        },
    )
    region: str = Field(description='Область', json_schema_extra={'example': 'Московская область'})
    products_group: list[ProductGroupSchema] = Field(
        description='Группа товаров',
        json_schema_extra={'example': [{'ID': 123, 'name': 'XPS'}]},
    )
    customer_delivery_cost: Decimal = Field(
        description='Стоимость покупателя (макс. стоимость)',
        json_schema_extra={'example': Decimal('322.52')},
    )
    expeditor_delivery_cost: Decimal = Field(
        description='Стоимость перевозчика',
        json_schema_extra={'example': Decimal('322.52')},
    )
    vat: VATEnum = Field(description='НДС', json_schema_extra={'example': VATEnum.VAT_22_PERCENT})
    gross_weight: GrossWeightEnum = Field(
        description='Вес брутто', json_schema_extra={'example': GrossWeightEnum.UP_TO_5_TONS}
    )
    search_time: Decimal = Field(description='Время поиска (в часах)', json_schema_extra={'example': Decimal('1.5')})
    delivery_time: Decimal = Field(
        description='Время доставки (в часах)', json_schema_extra={'example': Decimal('2.5')}
    )
    vehicle_types: list[VehicleTypeSchema] = Field(description='Виды ТС')


class SuggestDirectionCostsResponse(OutputSchema):
    """Схема ответа подбора стоимостей по направлению."""

    direction_costs: list[DirectionCostSchema] = Field(
        description='Стоимости по направлению',
        json_schema_extra={'example': []},
    )

    @classmethod
    def from_result(cls: type[Self], result: SuggestDirectionCostsResult) -> Self:
        return cls(
            direction_costs=[
                DirectionCostSchema(
                    id=direction_cost.id,
                    loading_place=LoadingPlaceSchema(
                        id=direction_cost.loading_place.id,
                        name=direction_cost.loading_place.name,
                        type=direction_cost.loading_place.type,
                    ),
                    region=direction_cost.region,
                    products_group=[
                        ProductGroupSchema(id=product_group.id, name=product_group.name)
                        for product_group in direction_cost.product_groups
                    ],
                    customer_delivery_cost=direction_cost.customer_delivery_cost,
                    expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                    vat=DOMAIN_TO_API_VAT[direction_cost.vat],
                    gross_weight=GrossWeightEnum(direction_cost.gross_weight),
                    search_time=direction_cost.search_time,
                    delivery_time=direction_cost.delivery_time,
                    vehicle_types=[
                        VehicleTypeSchema(
                            id=vehicle_type.id,
                            name=vehicle_type.name,
                        )
                        for vehicle_type in direction_cost.vehicle_types
                    ],
                )
                for direction_cost in result.direction_costs
            ],
        )
