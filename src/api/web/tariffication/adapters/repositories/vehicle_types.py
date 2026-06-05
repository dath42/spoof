from typing import ClassVar

from sqlalchemy import func, or_, select
from sqlalchemy.orm import InstrumentedAttribute, joinedload, load_only
from sqlalchemy.orm.strategy_options import _AbstractLoad

from src.api.web.tariffication.application.actions.get_vehicle_types.sorting_enum import VehicleTypeSortingEnum
from src.api.web.tariffication.application.repo_dto.vehicle_types import (
    GetVehicleTypesRepoInput,
    GetVehicleTypesRepoOutput,
    VehicleTypeRepoOutputDTO,
)
from src.api.web.tariffication.application.repositories.vehicle_types import (
    VehicleTypesForReadAbstractRepo,
)
from src.shared_kernel.adapters.paginator import alchemy_paginator
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.adapters.sorter import alchemy_sorter
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import UOMClassifier, VehicleType


class VehicleTypesForReadAlchemyRepo(VehicleTypesForReadAbstractRepo, AlchemyBaseRepo):
    _VEHICLE_TYPES_SORT_MAP: ClassVar[dict[VehicleTypeSortingEnum, InstrumentedAttribute]] = {
        VehicleTypeSortingEnum.ID: VehicleType.id,
        VehicleTypeSortingEnum.NAME: VehicleType.name,
        VehicleTypeSortingEnum.BODY_TYPE: VehicleType.body_type,
        VehicleTypeSortingEnum.VOLUME: VehicleType.volume,
        VehicleTypeSortingEnum.LIFTING_CAPACITY: VehicleType.lifting_capacity,
        VehicleTypeSortingEnum.IS_DELIVERY_ALLOWED: VehicleType.is_allowed_for_delivery,
        VehicleTypeSortingEnum.IS_PICKUP_ALLOWED: VehicleType.is_allowed_for_pickup,
        VehicleTypeSortingEnum.IS_MANIPULATOR: VehicleType.is_manipulator,
        VehicleTypeSortingEnum.LOAD_CAPACITY_TYPE: VehicleType.lifting_capacity_type,
    }

    async def get_vehicle_types(self, repo_input: GetVehicleTypesRepoInput) -> GetVehicleTypesRepoOutput:
        async with self.session_manager.use_session() as session:
            base_stmt = select(VehicleType).where(
                VehicleType.type == repo_input.vehicle_type,
                VehicleType.is_archived.is_(False),
            )

            search_filters = []
            if repo_input.search_str:
                search_filters.append(
                    func.to_tsvector('russian', VehicleType.name).op('@@')(
                        func.plainto_tsquery('russian', repo_input.search_str),
                    ),
                )
            if repo_input.body_types:
                search_filters.append(VehicleType.body_type.in_(repo_input.body_types))

            if search_filters:
                base_stmt = base_stmt.where(or_(*search_filters))

            total_count = await session.scalar(select(func.count()).select_from(base_stmt.subquery()))

            order_exprs = alchemy_sorter(repo_input.sort_fields, self._VEHICLE_TYPES_SORT_MAP)
            ordered_stmt = base_stmt.order_by(*order_exprs) if order_exprs else base_stmt.order_by(VehicleType.id.asc())
            stmt = alchemy_paginator(
                ordered_stmt,
                repo_input.pagination,
            ).options(*self._get_vehicle_types_load_options())

            vehicle_types = [
                VehicleTypeRepoOutputDTO(
                    id=vehicle_type.id,
                    name=vehicle_type.name,
                    body_type=vehicle_type.body_type,
                    volume=vehicle_type.volume,
                    volume_uom=vehicle_type.volume_uom.short_name,
                    lifting_capacity=vehicle_type.lifting_capacity,
                    lifting_capacity_uom=vehicle_type.lifting_capacity_uom.short_name,
                    is_delivery_allowed=vehicle_type.is_allowed_for_delivery,
                    is_pickup_allowed=vehicle_type.is_allowed_for_pickup,
                    is_manipulator=vehicle_type.is_manipulator,
                    load_capacity_type=vehicle_type.lifting_capacity_type,
                    vehicle_type=vehicle_type.type,
                )
                for vehicle_type in (await session.scalars(stmt))
            ]

        return GetVehicleTypesRepoOutput(vehicle_types=vehicle_types, total_count=total_count or 0)

    @staticmethod
    def _get_vehicle_types_load_options() -> tuple[_AbstractLoad, _AbstractLoad, _AbstractLoad]:
        return (
            load_only(
                VehicleType.id,
                VehicleType.name,
                VehicleType.type,
                VehicleType.body_type,
                VehicleType.lifting_capacity_type,
                VehicleType.volume,
                VehicleType.lifting_capacity,
                VehicleType.is_allowed_for_delivery,
                VehicleType.is_allowed_for_pickup,
                VehicleType.is_manipulator,
                VehicleType.volume_uom_id,
                VehicleType.lifting_capacity_uom_id,
            ),
            joinedload(VehicleType.volume_uom).load_only(UOMClassifier.short_name),
            joinedload(VehicleType.lifting_capacity_uom).load_only(UOMClassifier.short_name),
        )


class VehicleTypesForReadInMemoryRepo(VehicleTypesForReadAbstractRepo):
    _VEHICLE_TYPES_DTO_SORT_ATTR: ClassVar[dict[VehicleTypeSortingEnum, str]] = {
        VehicleTypeSortingEnum.ID: 'id',
        VehicleTypeSortingEnum.NAME: 'name',
        VehicleTypeSortingEnum.BODY_TYPE: 'body_type',
        VehicleTypeSortingEnum.VOLUME: 'volume',
        VehicleTypeSortingEnum.LIFTING_CAPACITY: 'lifting_capacity',
        VehicleTypeSortingEnum.IS_DELIVERY_ALLOWED: 'is_delivery_allowed',
        VehicleTypeSortingEnum.IS_PICKUP_ALLOWED: 'is_pickup_allowed',
        VehicleTypeSortingEnum.IS_MANIPULATOR: 'is_manipulator',
        VehicleTypeSortingEnum.LOAD_CAPACITY_TYPE: 'load_capacity_type',
    }

    def __init__(self):
        super().__init__()
        self.vehicle_types: list[VehicleTypeRepoOutputDTO] = []

    async def get_vehicle_types(self, repo_input: GetVehicleTypesRepoInput) -> GetVehicleTypesRepoOutput:
        search_value = repo_input.search_str.lower() if repo_input.search_str else None
        filtered = [
            vehicle_type
            for vehicle_type in self.vehicle_types
            if vehicle_type.vehicle_type == repo_input.vehicle_type
            and not vehicle_type.is_archived
            and (
                not search_value
                or search_value in vehicle_type.name.lower()
                or vehicle_type.body_type in repo_input.body_types
            )
        ]
        sorted_types = self._sort(filtered, repo_input.sort_fields)
        total_count = len(sorted_types)
        paginated = self._paginate(sorted_types, repo_input.pagination)
        return GetVehicleTypesRepoOutput(vehicle_types=paginated, total_count=total_count)

    @classmethod
    def _sort(
        cls,
        vehicle_types: list[VehicleTypeRepoOutputDTO],
        sort_fields: list[VehicleTypeSortingEnum] | None,
    ) -> list[VehicleTypeRepoOutputDTO]:
        if not sort_fields:
            return sorted(vehicle_types, key=lambda item: item.id)

        sorted_types = list(vehicle_types)
        for sort_field in reversed(sort_fields):
            original = type(sort_field)(sort_field.original_value)
            attr_name = cls._VEHICLE_TYPES_DTO_SORT_ATTR[original]
            reverse = sort_field.is_descending or False
            sorted_types.sort(key=lambda item, name=attr_name: getattr(item, name), reverse=reverse)
        return sorted_types

    @staticmethod
    def _paginate(
        vehicle_types: list[VehicleTypeRepoOutputDTO],
        pagination: PageSizePagination,
    ) -> list[VehicleTypeRepoOutputDTO]:
        start = pagination.size * (pagination.page - 1)
        return vehicle_types[start : start + pagination.size]
