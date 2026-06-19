from decimal import Decimal
from typing import Self

from pydantic import Field

from src.api.web.tariffication.application.actions.get_delivery_rate.result import GetDeliveryRateResult
from src.api.web.tariffication.common_enums import DeliveryRulesEnum, GrossWeightEnum
from src.api.web.tariffication.common_schemas import (
    LoadingPlaceSchema,
    PeriodSchema,
    ResponsiblePersonSchema,
)
from src.api.web.tariffication.v1.delivery_rates.enums import (
    DOMAIN_TO_API_TIME_CONTROL_TYPE,
    DOMAIN_TO_API_VAT,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)
from src.api.web.tariffication.v1.delivery_rates.schemas import ProductGroupSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.shared_kernel.domain.finance.vat import VATEnum


class VehicleTypeSchema(IDSchema, BaseSchema):
    """Схема вида ТС"""

    name: str = Field(description='Название вида ТС', json_schema_extra={'example': 'Название ТС'})


class DirectionCostSchema(BaseSchema):
    """Стоимость по направлению"""

    loading_place: LoadingPlaceSchema = Field(description='Направление')
    region: str = Field(description='Область', json_schema_extra={'example': 'Московская область'})
    products_group: list[ProductGroupSchema] = Field(description='Группа товаров')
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


class GetDeliveryRateResponse(OutputSchema):
    """Схема ответа детальной информации об "Стоимость доставки и время поиска"."""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})
    loading_places: list[LoadingPlaceSchema] = Field(description='Список мест погрузки')
    period: PeriodSchema = Field(description='Период')
    time_control_type: TimeControlTypesEnum = Field(
        description='Реакция на нарушение лимитов времени поиска или доставки',
        json_schema_extra={'example': TimeControlTypesEnum.VIOLATION_WARNINGS},
    )
    delivery_rule: DeliveryRulesEnum = Field(
        description='Вариант правил доставки', json_schema_extra={'example': DeliveryRulesEnum.DEFAULT}
    )
    transportation_type: TransportationTypesEnum = Field(
        description='Тип перевозки', json_schema_extra={'example': TransportationTypesEnum.AUTO}
    )
    currency: CurrencyEnum = Field(description='Валюта', json_schema_extra={'example': CurrencyEnum.RUB})
    is_sum_with_vat: bool = Field(description='Сумма включает НДС')
    is_time_in_hours: bool = Field(description='Время поиска и доставки в часах')
    comment: str | None = Field(description='Комментарий', default=None)
    direction_costs: list[DirectionCostSchema] = Field(description='Стоимость доставки по направлениям')
    responsible_person: ResponsiblePersonSchema = Field(description='Ответственное лицо')

    @classmethod
    def from_result(cls: type[Self], result: GetDeliveryRateResult) -> Self:
        return cls(
            id=result.id,
            loading_places=[
                LoadingPlaceSchema(
                    id=loading_place.id,
                    name=loading_place.name,
                    type=loading_place.type,
                )
                for loading_place in result.loading_places
            ],
            period=PeriodSchema(start_at=result.period_start_at, end_at=result.period_end_at),
            time_control_type=DOMAIN_TO_API_TIME_CONTROL_TYPE[result.time_control_type],
            delivery_rule=DeliveryRulesEnum(result.delivery_rule),
            transportation_type=TransportationTypesEnum(result.transportation_type),
            currency=CurrencyEnum[result.currency.name],
            is_sum_with_vat=result.is_sum_with_vat,
            is_time_in_hours=result.is_time_in_hours,
            comment=result.comment,
            direction_costs=[
                DirectionCostSchema(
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
            responsible_person=ResponsiblePersonSchema(
                id=result.responsible_person.id,
                full_name=result.responsible_person.full_name,
                division=result.responsible_person.division,
            ),
        )
