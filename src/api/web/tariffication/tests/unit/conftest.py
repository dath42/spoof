from decimal import Decimal
from uuid import uuid4

import pytest

from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    AdditionalTransportExpensesParentRepoDTO,
)
from src.api.web.tariffication.application.repo_dto.nomenclatures import NomenclatureRepoDTO, NomenclaturesParentRepoDTO
from src.api.web.tariffication.application.repo_dto.vehicle_types import VehicleTypeRepoOutputDTO
from src.tariffication.domain.enums import BodyTypesEnum, LiftingCapacityTypesEnum, VehicleTypesEnum


@pytest.fixture
def additional_transport_expenses_parent_repo_dto_factory():
    def _factory(
        name: str,
        children: list[AdditionalTransportExpensesParentRepoDTO] | None = None,
    ) -> AdditionalTransportExpensesParentRepoDTO:
        return AdditionalTransportExpensesParentRepoDTO(
            id=uuid4().int,
            name=name,
            children=children or [],
        )

    return _factory


@pytest.fixture
def nomenclatures_parent_repo_dto_factory():
    def _factory(
        name: str,
        children: list[NomenclaturesParentRepoDTO] | None = None,
    ) -> NomenclaturesParentRepoDTO:
        return NomenclaturesParentRepoDTO(
            id=uuid4().int,
            name=name,
            children=children or [],
        )

    return _factory


@pytest.fixture
def nomenclature_repo_dto_factory():
    def _factory(name: str) -> NomenclatureRepoDTO:
        gen_id = uuid4().int
        return NomenclatureRepoDTO(
            id=gen_id,
            name=name,
            code=str(gen_id),
        )

    return _factory


@pytest.fixture
def create_vehicle_type_repo_output_dto():
    def _factory(
        *,
        id: int | None = None,
        name: str = '5т тент 90м3',
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
        body_type: BodyTypesEnum = BodyTypesEnum.CURTAIN,
        volume_uom: str = 'м3',
        lifting_capacity_uom: str = 'т',
        is_archived: bool = False,
    ) -> VehicleTypeRepoOutputDTO:
        return VehicleTypeRepoOutputDTO(
            id=id if id is not None else uuid4().int,
            name=name,
            body_type=body_type,
            volume=Decimal('90'),
            volume_uom=volume_uom,
            lifting_capacity=Decimal('5'),
            lifting_capacity_uom=lifting_capacity_uom,
            is_delivery_allowed=True,
            is_pickup_allowed=True,
            is_manipulator=False,
            load_capacity_type=LiftingCapacityTypesEnum.TO_5_TONS,
            vehicle_type=vehicle_type,
            is_archived=is_archived,
        )

    return _factory
