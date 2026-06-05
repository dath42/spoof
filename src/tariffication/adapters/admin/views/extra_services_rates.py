from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar

from src.shared_kernel.adapters.admin.base import MODEL_ATTR, AdminModelView
from src.tariffication.adapters.db.models.extra_services_rates import (
    AdditionalTransportExpense,
    AdditionalTransportExpenseParent,
    CartographicPolygon,
    CartographicPolygonParent,
    DirectionCondition,
    ExtraServicesRate,
    ExtraServicesUseCondition,
    ExtraServicesUseConditionParent,
    UseConditionFilter,
)


class CartographicPolygonParentAdmin(AdminModelView, model=CartographicPolygonParent):
    name = 'Папка Картографических полигонов'
    name_plural = 'Папки Картографических полигонов'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        CartographicPolygonParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        CartographicPolygonParent.id,
        CartographicPolygonParent.name,
        CartographicPolygonParent.parent,
        CartographicPolygonParent.nested_depth,
    ]


class CartographicPolygonAdmin(AdminModelView, model=CartographicPolygon):
    name = 'Картографический полигон'
    name_plural = 'Картографические полигоны'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        CartographicPolygon.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        CartographicPolygon.id,
        CartographicPolygon.name,
        CartographicPolygon.vehicle_type,
        CartographicPolygon.region,
    ]


class AdditionalTransportExpenseParentAdmin(AdminModelView, model=AdditionalTransportExpenseParent):
    name = 'Папка Видов дополнительных расходов на транспорт'
    name_plural = 'Папки Видов дополнительных расходов на транспорт'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        AdditionalTransportExpenseParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        AdditionalTransportExpenseParent.id,
        AdditionalTransportExpenseParent.name,
        AdditionalTransportExpenseParent.parent,
        AdditionalTransportExpenseParent.nested_depth,
    ]


class AdditionalTransportExpenseAdmin(AdminModelView, model=AdditionalTransportExpense):
    name = 'Вид дополнительных расходов на транспорт'
    name_plural = 'Виды дополнительных расходов на транспорт'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        AdditionalTransportExpense.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        AdditionalTransportExpense.id,
        AdditionalTransportExpense.name,
        AdditionalTransportExpense.vehicle_type,
        AdditionalTransportExpense.parent,
    ]


class ExtraServicesUseConditionParentAdmin(AdminModelView, model=ExtraServicesUseConditionParent):
    name = 'Папка Условий применения дополнительных услуг'
    name_plural = 'Папки Условий применения дополнительных услуг'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ExtraServicesUseConditionParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ExtraServicesUseConditionParent.id,
        ExtraServicesUseConditionParent.name,
        ExtraServicesUseConditionParent.parent,
        ExtraServicesUseConditionParent.nested_depth,
    ]


class ExtraServicesUseConditionAdmin(AdminModelView, model=ExtraServicesUseCondition):
    name = 'Условие применения дополнительных услуг'
    name_plural = 'Условия применения дополнительных услуг'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ExtraServicesUseCondition.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ExtraServicesUseCondition.id,
        ExtraServicesUseCondition.name,
        ExtraServicesUseCondition.parent,
        ExtraServicesUseCondition.counterparty_type,
    ]


class UseConditionFilterAdmin(AdminModelView, model=UseConditionFilter):
    name = 'Фильтр'
    name_plural = 'Фильтры'
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        UseConditionFilter.id,
        UseConditionFilter.extra_services_use_condition,
        UseConditionFilter.filter_type,
        UseConditionFilter.field_type,
    ]


class ExtraServicesRateAdmin(AdminModelView, model=ExtraServicesRate):
    name = 'Тариф доп. услуг'
    name_plural = 'Тарифы доп. услуг'
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ExtraServicesRate.id,
        ExtraServicesRate.status,
        ExtraServicesRate.period_start_at,
        ExtraServicesRate.responsible_person,
        ExtraServicesRate.currency,
    ]


class DirectionConditionAdmin(AdminModelView, model=DirectionCondition):
    name = 'Условие по направлениям'
    name_plural = 'Условия по направлениям'
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        DirectionCondition.id,
        DirectionCondition.extra_services_rate,
        DirectionCondition.region,
        DirectionCondition.sum,
        DirectionCondition.vat,
    ]
