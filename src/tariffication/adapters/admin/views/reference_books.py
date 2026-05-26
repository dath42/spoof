from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar

from src.shared_kernel.adapters.admin.base import MODEL_ATTR, AdminModelView
from src.tariffication.adapters.db.models.reference_books import (
    OKS,
    BusinessUnit,
    BusinessUnitParent,
    Checkpoint,
    ContainerLiftingCapacity,
    Counterparty,
    CountryClassifier,
    CustomsCodesIntrastat,
    Division,
    LineOfActivity,
    Nomenclature,
    NomenclatureParent,
    Organization,
    ProductGroup,
    ProductGroupParent,
    ProductionDivision,
    ProductionDivisionParent,
    RailwayStation,
    Region,
    RegionTimeZone,
    SalesRegion,
    SalesRegionParent,
    StrategicBusinessUnit,
    StrategicBusinessUnitParent,
    TransportationLoadingMethod,
    UOMClassifier,
    VehicleType,
)


class OKSAdmin(AdminModelView, model=OKS):
    name = 'ОКС'
    name_plural = 'ОКС'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        OKS.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        OKS.id,
        OKS.name,
        OKS.is_night_shipment_allowed,
        OKS.is_archived,
    ]


class SalesRegionParentAdmin(AdminModelView, model=SalesRegionParent):
    name = 'Папка региона продаж'
    name_plural = 'Папки регионов продаж'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        SalesRegionParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        SalesRegionParent.id,
        SalesRegionParent.name,
        SalesRegionParent.parent,
        SalesRegionParent.nested_depth,
    ]


class SalesRegionAdmin(AdminModelView, model=SalesRegion):
    name = 'Регион продаж'
    name_plural = 'Регионы продаж'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        SalesRegion.name,
        SalesRegion.country_name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        SalesRegion.id,
        SalesRegion.name,
        SalesRegion.country_name,
        SalesRegion.parent,
    ]


class ProductionDivisionParentAdmin(AdminModelView, model=ProductionDivisionParent):
    name = 'Папка производственного подразделения'
    name_plural = 'Папки производственных подразделений'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ProductionDivisionParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ProductionDivisionParent.id,
        ProductionDivisionParent.name,
        ProductionDivisionParent.parent,
        ProductionDivisionParent.nested_depth,
    ]


class ProductionDivisionAdmin(AdminModelView, model=ProductionDivision):
    name = 'Производственное подразделение'
    name_plural = 'Производственные подразделения'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ProductionDivision.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ProductionDivision.id,
        ProductionDivision.name,
        ProductionDivision.oks,
        ProductionDivision.sales_region,
    ]


class OrganizationAdmin(AdminModelView, model=Organization):
    name = 'Грузоотправитель'
    name_plural = 'Грузоотправители'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Organization.name,
        Organization.inn,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Organization.id,
        Organization.name,
        Organization.inn,
        Organization.production_division,
    ]


class ProductGroupParentAdmin(AdminModelView, model=ProductGroupParent):
    name = 'Папка группы товаров'
    name_plural = 'Папки групп товаров'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ProductGroupParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ProductGroupParent.id,
        ProductGroupParent.name,
        ProductGroupParent.parent,
        ProductGroupParent.is_archived,
    ]


class ProductGroupAdmin(AdminModelView, model=ProductGroup):
    name = 'Группа товаров'
    name_plural = 'Группы товаров'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ProductGroup.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ProductGroup.id,
        ProductGroup.name,
        ProductGroup.parent,
        ProductGroup.is_archived,
    ]


class NomenclatureParentAdmin(AdminModelView, model=NomenclatureParent):
    name = 'Папка номенклатур'
    name_plural = 'Папки номенклатур'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        NomenclatureParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        NomenclatureParent.id,
        NomenclatureParent.name,
        NomenclatureParent.parent,
        NomenclatureParent.nested_depth,
    ]


class NomenclatureAdmin(AdminModelView, model=Nomenclature):
    name = 'Номенклатура'
    name_plural = 'Номенклатуры'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Nomenclature.name,
        Nomenclature.ekn,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Nomenclature.id,
        Nomenclature.name,
        Nomenclature.ekn,
        Nomenclature.parent,
    ]


class RegionAdmin(AdminModelView, model=Region):
    name = 'Регион'
    name_plural = 'Регионы'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Region.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Region.id,
        Region.name,
        Region.type,
        Region.parent,
    ]


class RegionTimeZoneAdmin(AdminModelView, model=RegionTimeZone):
    name = 'Часовой пояс'
    name_plural = 'Часовые пояса'
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        RegionTimeZone.id,
        RegionTimeZone.region,
        RegionTimeZone.timezone,
        RegionTimeZone.period_start_at,
    ]


class RailwayStationAdmin(AdminModelView, model=RailwayStation):
    name = 'ЖД станция'
    name_plural = 'ЖД станции'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        RailwayStation.name,
        RailwayStation.esr_code,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        RailwayStation.id,
        RailwayStation.name,
        RailwayStation.esr_code,
        RailwayStation.region,
    ]


class ContainerLiftingCapacityAdmin(AdminModelView, model=ContainerLiftingCapacity):
    name = 'Грузоподъёмность контейнера'
    name_plural = 'Грузоподъёмности контейнеров'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ContainerLiftingCapacity.country,
        ContainerLiftingCapacity.delivery_place,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ContainerLiftingCapacity.id,
        ContainerLiftingCapacity.country,
        ContainerLiftingCapacity.delivery_place,
        ContainerLiftingCapacity.lifting_capacity,
    ]


class VehicleTypeAdmin(AdminModelView, model=VehicleType):
    name = 'Вид ТС'
    name_plural = 'Виды ТС'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        VehicleType.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        VehicleType.id,
        VehicleType.name,
        VehicleType.type,
        VehicleType.body_type,
    ]


class TransportationLoadingMethodAdmin(AdminModelView, model=TransportationLoadingMethod):
    name = 'Способ загрузки транспорта'
    name_plural = 'Способы загрузки транспорта'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        TransportationLoadingMethod.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        TransportationLoadingMethod.id,
        TransportationLoadingMethod.name,
        TransportationLoadingMethod.is_archived,
    ]


class UOMClassifierAdmin(AdminModelView, model=UOMClassifier):
    name = 'Классификатор единиц измерения'
    name_plural = 'Классификаторы единиц измерения'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        UOMClassifier.name,
        UOMClassifier.code,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        UOMClassifier.id,
        UOMClassifier.name,
        UOMClassifier.code,
        UOMClassifier.short_name,
    ]


class CountryClassifierAdmin(AdminModelView, model=CountryClassifier):
    name = 'Классификатор стран мира'
    name_plural = 'Классификаторы стран мира'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        CountryClassifier.name,
        CountryClassifier.code,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        CountryClassifier.id,
        CountryClassifier.name,
        CountryClassifier.code,
        CountryClassifier.is_archived,
    ]


class CounterpartyAdmin(AdminModelView, model=Counterparty):
    name = 'Контрагент'
    name_plural = 'Контрагенты'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Counterparty.name,
        Counterparty.inn,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Counterparty.id,
        Counterparty.name,
        Counterparty.inn,
        Counterparty.status,
    ]


class CustomsCodesIntrastatAdmin(AdminModelView, model=CustomsCodesIntrastat):
    name = 'Таможенный код Интрастат'
    name_plural = 'Таможенные коды Интрастат'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        CustomsCodesIntrastat.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        CustomsCodesIntrastat.id,
        CustomsCodesIntrastat.name,
        CustomsCodesIntrastat.is_raw_materials,
        CustomsCodesIntrastat.is_archived,
    ]


class BusinessUnitParentAdmin(AdminModelView, model=BusinessUnitParent):
    name = 'Папка Бизнес единиц'
    name_plural = 'Папки Бизнес единиц'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        BusinessUnitParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        BusinessUnitParent.id,
        BusinessUnitParent.name,
        BusinessUnitParent.parent,
        BusinessUnitParent.nested_depth,
    ]


class BusinessUnitAdmin(AdminModelView, model=BusinessUnit):
    name = 'Бизнес единица'
    name_plural = 'Бизнес единицы'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        BusinessUnit.name,
        BusinessUnit.code,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        BusinessUnit.id,
        BusinessUnit.name,
        BusinessUnit.code,
        BusinessUnit.parent,
    ]


class StrategicBusinessUnitParentAdmin(AdminModelView, model=StrategicBusinessUnitParent):
    name = 'Папка стратегических Бизнес единиц'
    name_plural = 'Папки стратегических Бизнес единиц'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        StrategicBusinessUnitParent.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        StrategicBusinessUnitParent.id,
        StrategicBusinessUnitParent.name,
        StrategicBusinessUnitParent.parent,
        StrategicBusinessUnitParent.nested_depth,
    ]


class StrategicBusinessUnitAdmin(AdminModelView, model=StrategicBusinessUnit):
    name = 'Стратегическая Бизнес единица'
    name_plural = 'Стратегические Бизнес единицы'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        StrategicBusinessUnit.name,
        StrategicBusinessUnit.code,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        StrategicBusinessUnit.id,
        StrategicBusinessUnit.name,
        StrategicBusinessUnit.code,
        StrategicBusinessUnit.parent,
    ]


class LineOfActivityAdmin(AdminModelView, model=LineOfActivity):
    name = 'Направление деятельности предприятия'
    name_plural = 'Направления деятельности предприятия'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        LineOfActivity.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        LineOfActivity.id,
        LineOfActivity.name,
        LineOfActivity.business_unit,
        LineOfActivity.strategic_business_unit,
    ]


class CheckpointAdmin(AdminModelView, model=Checkpoint):
    name = 'Контрольно-пропускной пункт'
    name_plural = 'Контрольно-пропускные пункты'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Checkpoint.name,
        Checkpoint.address,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Checkpoint.id,
        Checkpoint.name,
        Checkpoint.address,
        Checkpoint.is_archived,
    ]


class DivisionAdmin(AdminModelView, model=Division):
    name = 'Подразделение'
    name_plural = 'Подразделения'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Division.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Division.id,
        Division.name,
        Division.production_division,
        Division.oks,
    ]
