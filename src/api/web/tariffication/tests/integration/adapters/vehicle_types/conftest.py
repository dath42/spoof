from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.web.tariffication.application.actions.get_vehicle_types.sorting_enum import VehicleTypeSortingEnum
from src.api.web.tariffication.application.repo_dto.vehicle_types import GetVehicleTypesRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.tariffication.adapters.db.models.reference_books import UOMClassifier, VehicleType
from src.tariffication.domain.enums import (
    BodyTypesEnum,
    LiftingCapacityTypesEnum,
    VehicleTypesEnum,
)


@pytest.fixture
def create_uom_classifier(db_session: AsyncSession):
    async def _factory(
        *,
        name: str = 'Кубический метр',
        short_name: str = 'м3',
        code: str = 'm3',
        is_archived: bool = False,
    ) -> UOMClassifier:
        obj = UOMClassifier(
            name=name,
            short_name=short_name,
            code=code,
            guid=uuid4(),
            is_archived=is_archived,
        )
        db_session.add(obj)
        await db_session.flush([obj])
        return obj

    return _factory


@pytest.fixture
def create_vehicle_type(db_session: AsyncSession, create_uom_classifier):
    async def _factory(
        *,
        name: str = '5т тент 90м3',
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
        body_type: BodyTypesEnum = BodyTypesEnum.CURTAIN,
        volume_uom: UOMClassifier | None = None,
        lifting_capacity_uom: UOMClassifier | None = None,
        is_archived: bool = False,
    ) -> VehicleType:
        volume_uom_obj = volume_uom or await create_uom_classifier(short_name='м3', code='m3')
        lifting_capacity_uom_obj = lifting_capacity_uom or await create_uom_classifier(
            name='Тонна',
            short_name='т',
            code='t',
        )
        obj = VehicleType(
            name=name,
            type=vehicle_type,
            body_type=body_type,
            lifting_capacity_type=LiftingCapacityTypesEnum.TO_5_TONS,
            volume=Decimal('90'),
            volume_uom_id=volume_uom_obj.id,
            lifting_capacity=Decimal('5'),
            lifting_capacity_uom_id=lifting_capacity_uom_obj.id,
            is_allowed_for_delivery=True,
            is_allowed_for_pickup=True,
            is_connected_to_eshop=False,
            is_auto_suggest_for_selection=False,
            is_auto_invoicing_allowed=False,
            is_manipulator=False,
            length=Decimal('1'),
            width=Decimal('1'),
            height=Decimal('1'),
            guid=uuid4(),
            is_archived=is_archived,
        )
        db_session.add(obj)
        await db_session.flush([obj])
        return obj

    return _factory


@pytest.fixture
def get_vehicle_types_repo_input():
    def _factory(
        *,
        vehicle_type: VehicleTypesEnum,
        search_str: str | None = None,
        page: int = 1,
        size: int = 100,
        sort_fields: list[VehicleTypeSortingEnum] | None = None,
    ) -> GetVehicleTypesRepoInput:
        return GetVehicleTypesRepoInput(
            vehicle_type=vehicle_type,
            pagination=PageSizePagination(page=page, size=size),
            search_str=search_str,
            sort_fields=sort_fields,
        )

    return _factory
