from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar

from src.shared_kernel.adapters.admin.base import MODEL_ATTR, AdminModelView
from src.tariffication.adapters.db.models.delivery_rates import DeliveryRate, DirectionCost


class DeliveryRateAdmin(AdminModelView, model=DeliveryRate):
    name = 'Тариф доставки'
    name_plural = 'Тарифы доставки'
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        DeliveryRate.id,
        DeliveryRate.status,
        DeliveryRate.transportation_type,
        DeliveryRate.period_start_at,
        DeliveryRate.responsible_person,
    ]


class DirectionCostAdmin(AdminModelView, model=DirectionCost):
    name = 'Стоимость направления'
    name_plural = 'Стоимости направлений'
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        DirectionCost.id,
        DirectionCost.delivery_rate,
        DirectionCost.region,
        DirectionCost.vehicle_type,
        DirectionCost.vat,
    ]
