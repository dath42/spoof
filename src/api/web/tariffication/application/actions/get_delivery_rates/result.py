from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from src.shared_kernel.application.result import Result
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import StatusesEnum, TransportationTypesEnum


@dataclass(frozen=True)
class ResponsiblePersonResultDTO:
    id: int
    full_name: str
    division: str | None


@dataclass(frozen=True)
class DeliveryRateResultDTO:
    id: int
    status: StatusesEnum
    created_at: dt.datetime
    transportation_type: TransportationTypesEnum
    loading_places: str
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    currency: CurrencyEnum
    comment: str | None
    responsible_person: ResponsiblePersonResultDTO


@dataclass(frozen=True)
class GetDeliveryRatesResult(Result):
    delivery_rates: tuple[DeliveryRateResultDTO, ...]
    total_count: int
