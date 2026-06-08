from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_cartographic_polygon_parents.result import (
        CartographicPolygonParentResultDTO,
    )


class LoadingPlaceSchema(BaseSchema):
    """Схема места погрузки"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Название', json_schema_extra={'example': 'Склад Выборг, Рязань'})
    type: LoadingPlaceTypesEnum = Field(
        description='Тип места погрузки', json_schema_extra={'example': LoadingPlaceTypesEnum.REGION}
    )


class ResponsiblePersonSchema(BaseSchema):
    """Схема ответственного лица"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    full_name: str = Field(description='Полное имя', json_schema_extra={'example': 'Иванов Иван Иванович'})
    production_division: str | None = Field(
        description='Подразделение', json_schema_extra={'example': 'Склад Техно'}, default=None
    )


class PeriodSchema(BaseSchema):
    """Схема периода действия"""

    start_at: dt.datetime = Field(
        description='Начало действия периода', json_schema_extra={'example': dt.datetime.now()}
    )
    end_at: dt.datetime | None = Field(
        description='Конец действия периода', json_schema_extra={'example': dt.datetime.now()}, default=None
    )


class ParentIDSchema(BaseSchema):
    parent_id: int | None = Field(
        default=None,
        description='ID родителя',
        json_schema_extra={'example': 1123},
        ge=1,
        alias='parentID',
    )


class ParentSchema(IDSchema):
    name: str = Field(description='Название', json_schema_extra={'example': '2 места погрузки'})


class ReadParentSchema(IDSchema, BaseSchema):
    name: str = Field(description='Название', json_schema_extra={'example': 'Папка в папке'})
    children: list[ReadParentSchema] = Field(
        description='Дочерние элементы',
        json_schema_extra={'example': [{'id': 2, 'name': 'Пример дочернего элемента', 'children': []}]},
    )

    @classmethod
    def from_result(cls: type[Self], dto: CartographicPolygonParentResultDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            children=[cls.from_result(child) for child in dto.children],
        )


class WriteParentSchema(ParentIDSchema, BaseSchema):
    name: str = Field(description='Название', json_schema_extra={'example': 'Папка в папке'})


class UpdateParentSchema(IDSchema, BaseSchema):
    pass


class NomenclatureSchema(IDSchema):
    name: str = Field(description='Название номенклатуры', json_schema_extra={'example': 'Услуга перевозки'})
