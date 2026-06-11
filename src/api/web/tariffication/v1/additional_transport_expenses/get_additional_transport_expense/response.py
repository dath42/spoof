from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.application.actions.get_additional_transport_expense.result import (
    GetAdditionalTransportExpenseResult,
)
from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.api.web.tariffication.common_schemas import NomenclatureSchema, ParentSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema


class GetAdditionalTransportExpenseSchema(IDSchema, OutputSchema):
    """Детальная информация по дополнительным расходам на транспорт."""

    name: str = Field(description='Название', json_schema_extra={'example': 'Доп. расход'})
    parent: ParentSchema | None = Field(
        description='Родитель',
        default=None,
    )
    nomenclature: NomenclatureSchema | None = Field(
        description='Номенклатура',
        default=None,
    )
    is_delivery_rate: bool | None = Field(
        description='Признак тарифа доставки',
        json_schema_extra={'example': True},
        default=None,
    )
    vehicle_type: VehicleTypeEnum = Field(description='Вид ТС', json_schema_extra={'example': VehicleTypeEnum.AUTO})
    is_archived: bool = Field(description='Признак архивности')

    @classmethod
    def from_result(cls, dto: GetAdditionalTransportExpenseResult) -> GetAdditionalTransportExpenseSchema:
        return cls(
            id=dto.id,
            name=dto.name,
            parent=ParentSchema(
                id=dto.parent.id,
                name=dto.parent.name,
            )
            if dto.parent
            else None,
            nomenclature=NomenclatureSchema(
                id=dto.nomenclature.id,
                name=dto.nomenclature.name,
            )
            if dto.nomenclature
            else None,
            is_delivery_rate=dto.is_delivery_rate,
            vehicle_type=dto.vehicle_type,
            is_archived=dto.is_archived,
        )
