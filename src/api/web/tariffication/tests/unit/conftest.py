import datetime as dt
from decimal import Decimal
from uuid import uuid4

import pytest

from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    AdditionalTransportExpenseNomenclatureDetailRepoDTO,
    AdditionalTransportExpenseParentDetailRepoDTO,
    AdditionalTransportExpenseRepoDTO,
    AdditionalTransportExpensesParentRepoDTO,
    GetAdditionalTransportExpenseRepoOutput,
)
from src.api.web.tariffication.application.repo_dto.delivery_rates import (
    DeliveryRateRepoOutputDTO,
    DirectionCostProductGroupRepoOutputDTO,
    DirectionCostRepoOutputDTO,
    DirectionCostVehicleTypeRepoOutputDTO,
    GetDeliveryRateRepoOutput,
    LoadingPlaceRepoOutputDTO,
    ResponsiblePersonRepoOutputDTO,
)
from src.api.web.tariffication.application.repo_dto.nomenclatures import NomenclatureRepoDTO, NomenclaturesParentRepoDTO
from src.api.web.tariffication.application.repo_dto.vehicle_types import VehicleTypeRepoOutputDTO
from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.shared_kernel.domain.enums import VATEnum
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import (
    BodyTypesEnum,
    DeliveryRulesEnum,
    LiftingCapacityTypesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
    VehicleTypesEnum,
)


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
def additional_transport_expense_repo_dto_factory():
    def _factory(
        name: str,
        is_delivery_rate: bool | None = True,
    ) -> AdditionalTransportExpenseRepoDTO:
        id_ = uuid4().int
        return AdditionalTransportExpenseRepoDTO(
            id=id_,
            name=name,
            code=str(id_),
            is_delivery_rate=is_delivery_rate,
        )

    return _factory


@pytest.fixture
def get_additional_transport_expense_repo_output_factory():
    def _factory(
        *,
        name: str = 'Доп. расход',
        is_delivery_rate: bool = True,
        is_archived: bool = False,
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
    ) -> GetAdditionalTransportExpenseRepoOutput:
        expense_id = uuid4().int
        return GetAdditionalTransportExpenseRepoOutput(
            id=expense_id,
            name=name,
            parent=AdditionalTransportExpenseParentDetailRepoDTO(
                id=uuid4().int,
                name='Папка доп расходов',
            ),
            nomenclature=AdditionalTransportExpenseNomenclatureDetailRepoDTO(
                id=uuid4().int,
                name='Номенклатура',
            ),
            is_delivery_rate=is_delivery_rate,
            vehicle_type=vehicle_type,
            is_archived=is_archived,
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


@pytest.fixture
def create_delivery_rate_repo_output_dto():
    def _factory(
        *,
        id: int | None = None,
        status: StatusesEnum = StatusesEnum.ACTIVE,
        created_at: dt.datetime | None = None,
        transportation_type: TransportationTypesEnum = TransportationTypesEnum.AUTO,
        loading_places: str = 'Москва, СПб',
        period_start_at: dt.datetime | None = None,
        period_end_at: dt.datetime | None = None,
        currency: CurrencyEnum = CurrencyEnum.RUB,
        comment: str | None = 'Тестовый комментарий',
        responsible_person_id: int | None = None,
        responsible_person_full_name: str = 'Иванов Иван',
        responsible_person_division: str | None = 'Склад Техно',
        loading_region_ids: tuple[int, ...] = (),
        loading_railway_station_ids: tuple[int, ...] = (),
    ) -> DeliveryRateRepoOutputDTO:
        person_id = responsible_person_id if responsible_person_id is not None else uuid4().int
        now = dt.datetime.now(tz=dt.UTC)
        return DeliveryRateRepoOutputDTO(
            id=id if id is not None else uuid4().int,
            status=status,
            created_at=created_at or now,
            transportation_type=transportation_type,
            loading_places=loading_places,
            period_start_at=period_start_at or now,
            period_end_at=period_end_at,
            currency=currency,
            comment=comment,
            responsible_person=ResponsiblePersonRepoOutputDTO(
                id=person_id,
                full_name=responsible_person_full_name,
                division=responsible_person_division,
            ),
            loading_region_ids=loading_region_ids,
            loading_railway_station_ids=loading_railway_station_ids,
        )

    return _factory


@pytest.fixture
def create_get_delivery_rate_repo_output_dto():
    def _factory(
        *,
        id: int | None = None,
        loading_places: tuple[LoadingPlaceRepoOutputDTO, ...] | None = None,
        period_start_at: dt.datetime | None = None,
        period_end_at: dt.datetime | None = None,
        time_control_type: TimeControlTypesEnum = TimeControlTypesEnum.VIOLATION_WARNINGS,
        delivery_rule: DeliveryRulesEnum = DeliveryRulesEnum.DEFAULT,
        transportation_type: TransportationTypesEnum = TransportationTypesEnum.AUTO,
        currency: CurrencyEnum = CurrencyEnum.RUB,
        is_sum_with_vat: bool = True,
        is_time_in_hours: bool = True,
        comment: str | None = 'Тестовый тариф',
        direction_costs: tuple[DirectionCostRepoOutputDTO, ...] | None = None,
        responsible_person_id: int | None = None,
        responsible_person_full_name: str = 'Иванов Иван',
        responsible_person_division: str | None = 'Склад Техно',
    ) -> GetDeliveryRateRepoOutput:
        person_id = responsible_person_id if responsible_person_id is not None else uuid4().int
        now = dt.datetime.now(tz=dt.UTC)
        default_direction_cost = DirectionCostRepoOutputDTO(
            id=1,
            loading_place=LoadingPlaceRepoOutputDTO(
                id=10,
                name='Рязань',
                type=LoadingPlaceTypesEnum.REGION,
            ),
            region='Московская область',
            product_groups=(
                DirectionCostProductGroupRepoOutputDTO(id=100, name='XPS'),
            ),
            customer_delivery_cost=Decimal('322.52'),
            expeditor_delivery_cost=Decimal('300.00'),
            vat=VATEnum.VAT_TWENTY_TWO,
            gross_weight=1000,
            search_time=Decimal('1.5'),
            delivery_time=Decimal('2.5'),
            vehicle_types=(
                DirectionCostVehicleTypeRepoOutputDTO(id=200, name='5т тент'),
            ),
        )
        return GetDeliveryRateRepoOutput(
            id=id if id is not None else uuid4().int,
            loading_places=loading_places
            or (
                LoadingPlaceRepoOutputDTO(id=1, name='Москва', type=LoadingPlaceTypesEnum.REGION),
            ),
            period_start_at=period_start_at or now,
            period_end_at=period_end_at,
            time_control_type=time_control_type,
            delivery_rule=delivery_rule,
            transportation_type=transportation_type,
            currency=currency,
            is_sum_with_vat=is_sum_with_vat,
            is_time_in_hours=is_time_in_hours,
            comment=comment,
            direction_costs=direction_costs or (default_direction_cost,),
            responsible_person=ResponsiblePersonRepoOutputDTO(
                id=person_id,
                full_name=responsible_person_full_name,
                division=responsible_person_division,
            ),
        )

    return _factory
