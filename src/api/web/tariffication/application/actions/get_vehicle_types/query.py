from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_vehicle_types.sorting_enum import VehicleTypeSortingEnum
from src.api.web.tariffication.application.repo_dto.vehicle_types import GetVehicleTypesRepoInput
from src.api.web.tariffication.common_enums import BodyTypeEnum, VehicleTypeEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query
from src.tariffication.domain.enums import BodyTypesEnum, VehicleTypesEnum


VEHICLE_TYPE_ENUM_TO_DOMAIN: dict[VehicleTypeEnum, VehicleTypesEnum] = {
    VehicleTypeEnum.AUTO: VehicleTypesEnum.AUTO,
    VehicleTypeEnum.CONTAINER: VehicleTypesEnum.CONTAINER,
    VehicleTypeEnum.CARRIAGE: VehicleTypesEnum.CARRIAGE,
}

BODY_TYPE_ENUM_TO_DOMAIN: dict[BodyTypeEnum, BodyTypesEnum] = {
    BodyTypeEnum.CURTAIN: BodyTypesEnum.CURTAIN,
    BodyTypeEnum.REEFER: BodyTypesEnum.REEFER,
    BodyTypeEnum.ISOTHERMAL: BodyTypesEnum.ISOTHERMAL,
    BodyTypeEnum.OPEN: BodyTypesEnum.OPEN,
    BodyTypeEnum.CLOSED: BodyTypesEnum.CLOSED,
}


@dataclass(frozen=True)
class GetVehicleTypesQuery(Query):
    vehicle_type: VehicleTypeEnum
    pagination: PageSizePagination
    search_str: str | None = None
    sort_fields: list[VehicleTypeSortingEnum] | None = None

    def to_repo_input(self) -> GetVehicleTypesRepoInput:
        matched_body_types = self._get_matched_body_types()
        normalized_search_str = self.search_str.strip() if self.search_str else None
        return GetVehicleTypesRepoInput(
            vehicle_type=VEHICLE_TYPE_ENUM_TO_DOMAIN[self.vehicle_type],
            pagination=self.pagination,
            search_str=normalized_search_str,
            body_types=matched_body_types,
            sort_fields=tuple(self.sort_fields) if self.sort_fields else None,
        )

    def _get_matched_body_types(self) -> tuple[BodyTypesEnum, ...]:
        if not self.search_str:
            return ()

        search_value = self.search_str.strip().lower()
        if not search_value:
            return ()

        body_types: list[BodyTypesEnum] = []
        for body_type in BodyTypeEnum:
            if search_value in body_type.value.lower() or search_value in body_type.label.lower():
                body_types.append(BODY_TYPE_ENUM_TO_DOMAIN[body_type])

        return tuple(body_types)
