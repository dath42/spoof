import datetime as dt
from typing import Self

from pydantic import Field, model_validator

from src.api.web.tariffication.application.actions.suggest_direction_costs.query import SuggestDirectionCostsQuery
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.application.dto import PeriodDTO


class SuggestDirectionCostsWebInputQuery(InputQuery):
    """Параметры запроса подбора стоимостей по направлению."""

    period_start_at: dt.date = Field(
        ...,
        description='Начало действия периода',
        json_schema_extra={'example': dt.date.today().isoformat()},
    )
    period_end_at: dt.date = Field(
        ...,
        description='Конец действия периода',
        json_schema_extra={'example': dt.date.today().isoformat()},
    )
    loading_region_ids: list[int] | None = Field(
        default=None,
        description='Фильтр по регионам погрузки',
        json_schema_extra={'example': [12]},
    )
    loading_railway_station_ids: list[int] | None = Field(
        default=None,
        description='Фильтр по жд станциям погрузки',
        json_schema_extra={'example': [12]},
    )
    vehicle_type_id: int | None = Field(
        default=None,
        description='Фильтр по виду ТС',
        json_schema_extra={'example': 1},
        gt=0,
    )
    product_group_id: int | None = Field(
        default=None,
        description='Фильтр по группе товаров',
        json_schema_extra={'example': 1},
        gt=0,
    )

    @model_validator(mode='after')
    def validate_loading_places(self) -> Self:
        if not self.loading_region_ids and not self.loading_railway_station_ids:
            raise ValueError('Необходимо указать loadingRegionIds или loadingRailwayStationIds')
        return self

    def to_query(self) -> SuggestDirectionCostsQuery:
        period_start, period_end = self._date_to_period_bounds(self.period_start_at, self.period_end_at)
        return SuggestDirectionCostsQuery(
            period=PeriodDTO(
                start_at=period_start,
                end_at=period_end,
            ),
            loading_region_ids=tuple(self.loading_region_ids) if self.loading_region_ids else None,
            loading_railway_station_ids=tuple(self.loading_railway_station_ids)
            if self.loading_railway_station_ids
            else None,
            vehicle_type_id=self.vehicle_type_id,
            product_group_id=self.product_group_id,
        )

    @staticmethod
    def _date_to_period_bounds(
        period_start_at: dt.date,
        period_end_at: dt.date,
    ) -> tuple[dt.datetime, dt.datetime]:
        return (
            dt.datetime.combine(period_start_at, dt.time.min, tzinfo=dt.UTC),
            dt.datetime.combine(period_end_at, dt.time.max, tzinfo=dt.UTC),
        )
