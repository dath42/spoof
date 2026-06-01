from pydantic import Field

from src.api.web.tariffication.application.actions.get_vehicle_types.query import GetVehicleTypesQuery
from src.api.web.tariffication.application.actions.get_vehicle_types.sorting_enum import VehicleTypeSortingEnum
from src.api.web.tariffication.common_enums import VehicleTypeEnum
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetVehicleTypesInputQuery(PaginationSchema, InputQuery):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска',
        json_schema_extra={'example': '5т тент'},
        min_length=3,
    )
    vehicle_type: VehicleTypeEnum = Field(
        description='Вид транспортного средства',
        json_schema_extra={'example': VehicleTypeEnum.AUTO},
    )
    sort_fields: list[VehicleTypeSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
    )

    def to_query(self) -> GetVehicleTypesQuery:
        return GetVehicleTypesQuery(
            vehicle_type=self.vehicle_type,
            pagination=PageSizePagination(page=self.page, size=self.size),
            search_str=self.search_str,
            sort_fields=self.sort_fields,
        )
