from __future__ import annotations

import datetime as dt
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared_kernel.adapters.db.model_base import GUID, Base, IsArchived, IsExternal, Parent
from src.shared_kernel.adapters.db.types import CoordinateType, DecimalType, EnumType
from src.shared_kernel.domain.enums import TimeZoneEnum
from src.tariffication.domain.enums import (
    BodyTypesEnum,
    CounterpartyStatusesEnum,
    LiftingCapacityTypesEnum,
    RegionTypesEnum,
    VehicleTypesEnum,
)


class OKS(IsArchived, GUID, Base):
    __tablename__ = 'oks'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    start_time_daily_shipment: Mapped[dt.time] = mapped_column(sa.Time(timezone=True))
    end_time_daily_shipment: Mapped[dt.time] = mapped_column(sa.Time(timezone=True))
    is_night_shipment_allowed: Mapped[bool] = mapped_column(sa.Boolean)
    is_time_in_hours: Mapped[bool] = mapped_column(sa.Boolean)

    production_divisions: Mapped[list[ProductionDivision]] = relationship(back_populates='oks')


class SalesRegionParent(Parent, Base):
    __tablename__ = 'sales_region_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.sales_region_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[SalesRegionParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='SalesRegionParent.id',
        back_populates='children',
    )
    children: Mapped[list[SalesRegionParent]] = relationship(
        foreign_keys=[parent_id],
        back_populates='parent',
        lazy='selectin',
    )
    sales_regions: Mapped[list[SalesRegion]] = relationship(
        back_populates='parent',
        lazy='selectin',
    )


class SalesRegion(IsArchived, GUID, Base):
    __tablename__ = 'sales_regions'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    country_name: Mapped[str] = mapped_column(sa.String)
    parent_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.sales_region_parents.id', ondelete='RESTRICT'),
    )

    parent: Mapped[SalesRegionParent] = relationship(back_populates='sales_regions')
    production_divisions: Mapped[list[ProductionDivision]] = relationship(back_populates='sales_region')


class ProductionDivisionParent(Parent, Base):
    __tablename__ = 'production_division_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.production_division_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[ProductionDivisionParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='ProductionDivisionParent.id',
        back_populates='children',
    )
    children: Mapped[list[ProductionDivisionParent]] = relationship(
        foreign_keys=[parent_id],
        back_populates='parent',
        lazy='selectin',
    )
    production_divisions: Mapped[list[ProductionDivision]] = relationship(
        back_populates='parent',
        lazy='selectin',
    )


class ProductionDivision(IsArchived, GUID, Base):
    __tablename__ = 'production_divisions'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    oks_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.oks.id', ondelete='RESTRICT'),
    )
    sales_region_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.sales_regions.id', ondelete='RESTRICT'),
    )
    parent_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.production_division_parents.id', ondelete='RESTRICT'),
    )

    parent: Mapped[ProductionDivisionParent] = relationship(back_populates='production_divisions')
    oks: Mapped[OKS] = relationship(back_populates='production_divisions', lazy='selectin')
    sales_region: Mapped[SalesRegion] = relationship(back_populates='production_divisions', lazy='selectin')
    organizations: Mapped[list[Organization]] = relationship(back_populates='production_division')


class Organization(IsArchived, GUID, Base):
    __tablename__ = 'organizations'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    full_name: Mapped[str] = mapped_column(sa.String)
    inn: Mapped[str] = mapped_column(sa.String)
    kpp: Mapped[str | None] = mapped_column(sa.String, nullable=True)
    production_division_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.production_divisions.id', ondelete='RESTRICT'),
    )

    production_division: Mapped[ProductionDivision] = relationship(back_populates='organizations', lazy='selectin')


class ProductGroupParent(Parent, IsArchived, GUID, Base):
    __tablename__ = 'product_group_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.product_group_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[ProductGroupParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='ProductGroupParent.id',
        back_populates='children',
    )
    children: Mapped[list[ProductGroupParent]] = relationship(
        foreign_keys=[parent_id],
        back_populates='parent',
        lazy='selectin',
    )
    product_groups: Mapped[list[ProductGroup]] = relationship(
        back_populates='parent',
        lazy='selectin',
    )


class NomenclatureParent(Parent, IsArchived, GUID, Base):
    __tablename__ = 'nomenclature_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.nomenclature_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[NomenclatureParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='NomenclatureParent.id',
        back_populates='children',
    )
    children: Mapped[list[NomenclatureParent]] = relationship(
        foreign_keys=[parent_id],
        back_populates='parent',
        lazy='selectin',
    )
    nomenclatures: Mapped[list[Nomenclature]] = relationship(
        back_populates='parent',
        lazy='selectin',
    )

    def __str__(self):
        return f'{self.name} ({self.guid})'


m2m_product_group_nomenclature = sa.Table(
    'm2m_product_group_nomenclature',
    Base.metadata,
    sa.Column(
        'nomenclature_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.nomenclatures.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    sa.Column(
        'product_group_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.product_groups.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    schema='tariffication',
)


class ProductGroup(IsExternal, IsArchived, GUID, Base):
    __tablename__ = 'product_groups'
    __table_args__ = (
        sa.Index(
            'ix_tariffication_product_groups_name_trgm',
            'name',
            postgresql_using='gin',
            postgresql_ops={'name': 'gin_trgm_ops'},
        ),
        {'schema': 'tariffication'},
    )

    name: Mapped[str] = mapped_column(sa.String)
    is_all_products_required: Mapped[bool] = mapped_column(sa.Boolean)
    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.product_group_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[ProductGroupParent | None] = relationship(back_populates='product_groups')
    nomenclatures: Mapped[list[Nomenclature]] = relationship(
        secondary=m2m_product_group_nomenclature,
        back_populates='product_groups',
    )


class Nomenclature(IsArchived, GUID, Base):
    __tablename__ = 'nomenclatures'
    __table_args__ = (
        sa.Index(
            'ix_tariffication_nomenclatures_name_gin',
            sa.text('name'),
            postgresql_using='gin',
            postgresql_ops={'name': 'gin_trgm_ops'},
        ),
        {'schema': 'tariffication'},
    )

    name: Mapped[str] = mapped_column(sa.String)
    ekn: Mapped[str] = mapped_column(sa.String)
    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.nomenclature_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[NomenclatureParent | None] = relationship(back_populates='nomenclatures')
    product_groups: Mapped[list[ProductGroup]] = relationship(
        secondary=m2m_product_group_nomenclature,
        back_populates='nomenclatures',
    )

    def __str__(self):
        return f'{self.name} ({self.guid})'


class Region(Parent, GUID, IsArchived, Base):
    __tablename__ = 'regions'
    __table_args__ = (
        sa.Index(
            'ix_tariffication_regions_name_trgm',
            'name',
            postgresql_using='gin',
            postgresql_ops={'name': 'gin_trgm_ops'},
        ),
        {'schema': 'tariffication'},
    )

    name: Mapped[str] = mapped_column(sa.String())
    region_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.regions.id', ondelete='RESTRICT'),
        nullable=True,
    )
    latitude: Mapped[str] = mapped_column(CoordinateType)
    longitude: Mapped[str] = mapped_column(CoordinateType)
    type: Mapped[RegionTypesEnum | None] = mapped_column(EnumType(RegionTypesEnum), nullable=True)

    parent: Mapped[Region | None] = relationship(
        foreign_keys=[region_id],
        remote_side='Region.id',
        back_populates='children',
    )
    children: Mapped[list[Region]] = relationship(foreign_keys=[region_id], back_populates='parent')
    timezones: Mapped[list[RegionTimeZone]] = relationship(back_populates='region')
    railway_stations: Mapped[list[RailwayStation]] = relationship(back_populates='region')

    def __str__(self):
        return f'Регион id={self.id}, "{self.name}".'


class RegionTimeZone(IsArchived, GUID, Base):
    __tablename__ = 'region_timezones'
    __table_args__ = ({'schema': 'tariffication'},)

    timezone: Mapped[TimeZoneEnum] = mapped_column(EnumType(TimeZoneEnum))
    period_start_at: Mapped[dt.date] = mapped_column(sa.Date)
    region_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.regions.id', ondelete='RESTRICT'),
    )

    region: Mapped[Region] = relationship(back_populates='timezones')


class RailwayStation(Parent, IsArchived, GUID, Base):
    __tablename__ = 'railway_stations'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    esr_code: Mapped[str] = mapped_column(sa.String(6))
    railway_station_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.railway_stations.id', ondelete='RESTRICT'),
        nullable=True,
    )
    region_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.regions.id', ondelete='RESTRICT'),
    )

    parent: Mapped[RailwayStation | None] = relationship(
        foreign_keys=[railway_station_id],
        remote_side='RailwayStation.id',
        back_populates='children',
    )
    children: Mapped[list[RailwayStation]] = relationship(
        foreign_keys=[railway_station_id],
        back_populates='parent',
        lazy='selectin',
    )
    region: Mapped[Region] = relationship(back_populates='railway_stations', lazy='selectin')


m2m_vehicle_type_container_lifting_capacity = sa.Table(
    'm2m_vehicle_type_container_lifting_capacity',
    Base.metadata,
    sa.Column(
        'vehicle_type_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.vehicle_types.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    sa.Column(
        'container_lifting_capacity_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.container_lifting_capacities.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    schema='tariffication',
)


class ContainerLiftingCapacity(Base):
    __tablename__ = 'container_lifting_capacities'
    __table_args__ = ({'schema': 'tariffication'},)

    country: Mapped[str] = mapped_column(sa.String)
    delivery_place: Mapped[str] = mapped_column(sa.String)
    oks: Mapped[str] = mapped_column(sa.String)
    lifting_capacity: Mapped[Decimal] = mapped_column(DecimalType)
    uom_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.uom_classifiers.id', ondelete='RESTRICT'),
    )

    uom: Mapped[UOMClassifier] = relationship(lazy='noload')
    vehicle_types: Mapped[list[VehicleType]] = relationship(
        secondary=m2m_vehicle_type_container_lifting_capacity,
        back_populates='container_lifting_capacities',
    )


class VehicleType(IsArchived, GUID, Base):
    __tablename__ = 'vehicle_types'
    __table_args__ = (
        sa.Index(
            'ix_tariffication_vehicle_types_name_tsv',
            sa.text("to_tsvector('russian', name)"),
            postgresql_using='gin',
        ),
        {'schema': 'tariffication'},
    )

    name: Mapped[str] = mapped_column(sa.String)
    type: Mapped[VehicleTypesEnum] = mapped_column(EnumType(VehicleTypesEnum))
    body_type: Mapped[BodyTypesEnum] = mapped_column(EnumType(BodyTypesEnum))
    lifting_capacity_type: Mapped[LiftingCapacityTypesEnum] = mapped_column(EnumType(LiftingCapacityTypesEnum))
    volume: Mapped[Decimal] = mapped_column(DecimalType)
    volume_uom_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.uom_classifiers.id', ondelete='RESTRICT'),
    )
    lifting_capacity: Mapped[Decimal] = mapped_column(DecimalType)
    lifting_capacity_uom_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.uom_classifiers.id', ondelete='RESTRICT'),
    )
    is_allowed_for_delivery: Mapped[bool] = mapped_column(sa.Boolean)
    is_allowed_for_pickup: Mapped[bool] = mapped_column(sa.Boolean)
    is_connected_to_eshop: Mapped[bool] = mapped_column(sa.Boolean)
    is_auto_suggest_for_selection: Mapped[bool] = mapped_column(sa.Boolean)
    is_auto_invoicing_allowed: Mapped[bool] = mapped_column(sa.Boolean)
    is_manipulator: Mapped[bool] = mapped_column(sa.Boolean)
    length: Mapped[Decimal] = mapped_column(DecimalType)
    width: Mapped[Decimal] = mapped_column(DecimalType)
    height: Mapped[Decimal] = mapped_column(DecimalType)

    volume_uom: Mapped[UOMClassifier] = relationship(foreign_keys=[volume_uom_id], lazy='noload')
    lifting_capacity_uom: Mapped[UOMClassifier] = relationship(foreign_keys=[lifting_capacity_uom_id], lazy='noload')
    container_lifting_capacities: Mapped[list[ContainerLiftingCapacity]] = relationship(
        secondary=m2m_vehicle_type_container_lifting_capacity,
        back_populates='vehicle_types',
    )


class TransportationLoadingMethod(IsArchived, GUID, Base):
    __tablename__ = 'transportation_loading_methods'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)


class UOMClassifier(IsArchived, GUID, Base):
    __tablename__ = 'uom_classifiers'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    short_name: Mapped[str] = mapped_column(sa.String)
    code: Mapped[str] = mapped_column(sa.String)


class CountryClassifier(IsArchived, GUID, Base):
    __tablename__ = 'country_classifiers'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    code: Mapped[str] = mapped_column(sa.String)


class Counterparty(IsArchived, GUID, Base):
    __tablename__ = 'counterparties'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    full_name: Mapped[str] = mapped_column(sa.String)
    inn: Mapped[str] = mapped_column(sa.String)
    kpp: Mapped[str | None] = mapped_column(sa.String, nullable=True)
    business_line: Mapped[str] = mapped_column(sa.String)
    status: Mapped[CounterpartyStatusesEnum] = mapped_column(EnumType(CounterpartyStatusesEnum))


class CustomsCodesIntrastat(IsArchived, GUID, Base):
    __tablename__ = 'customs_codes_intrastat'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    is_raw_materials: Mapped[bool] = mapped_column(sa.Boolean)
    description: Mapped[str | None] = mapped_column(sa.Text, nullable=True)


class BusinessUnitParent(Parent, Base):
    __tablename__ = 'business_unit_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.business_unit_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[BusinessUnitParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='BusinessUnitParent.id',
        back_populates='children',
    )
    children: Mapped[list[BusinessUnitParent]] = relationship(
        foreign_keys=[parent_id],
        back_populates='parent',
        lazy='selectin',
    )
    business_units: Mapped[list[BusinessUnit]] = relationship(
        back_populates='parent',
        lazy='selectin',
    )


class BusinessUnit(IsArchived, GUID, Base):
    __tablename__ = 'business_units'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    code: Mapped[str] = mapped_column(sa.String)
    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.business_unit_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[BusinessUnitParent | None] = relationship(back_populates='business_units')
    lines_of_activity: Mapped[list[LineOfActivity]] = relationship(
        back_populates='business_unit',
        lazy='selectin',
    )


class StrategicBusinessUnitParent(Parent, Base):
    __tablename__ = 'strategic_business_unit_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.strategic_business_unit_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[StrategicBusinessUnitParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='StrategicBusinessUnitParent.id',
        back_populates='children',
    )
    children: Mapped[list[StrategicBusinessUnitParent]] = relationship(
        foreign_keys=[parent_id],
        back_populates='parent',
        lazy='selectin',
    )
    strategic_business_units: Mapped[list[StrategicBusinessUnit]] = relationship(
        back_populates='parent',
        lazy='selectin',
    )


class StrategicBusinessUnit(IsArchived, GUID, Base):
    __tablename__ = 'strategic_business_units'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    code: Mapped[str] = mapped_column(sa.String)
    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.strategic_business_unit_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[StrategicBusinessUnitParent | None] = relationship(back_populates='strategic_business_units')
    lines_of_activity: Mapped[list[LineOfActivity]] = relationship(
        back_populates='strategic_business_unit',
        lazy='selectin',
    )


class LineOfActivity(IsArchived, GUID, Base):
    __tablename__ = 'lines_of_activity'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    business_unit_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.business_units.id', ondelete='RESTRICT'),
        nullable=True,
    )
    strategic_business_unit_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.strategic_business_units.id', ondelete='RESTRICT'),
        nullable=True,
    )

    business_unit: Mapped[BusinessUnit | None] = relationship(back_populates='lines_of_activity', lazy='selectin')
    strategic_business_unit: Mapped[StrategicBusinessUnit | None] = relationship(
        back_populates='lines_of_activity',
        lazy='selectin',
    )


class Checkpoint(IsArchived, GUID, Base):
    __tablename__ = 'checkpoints'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    longitude: Mapped[str] = mapped_column(CoordinateType)
    latitude: Mapped[str] = mapped_column(CoordinateType)
    address: Mapped[str] = mapped_column(sa.String)


class Division(IsArchived, GUID, Base):
    __tablename__ = 'divisions'
    __table_args__ = (
        sa.Index(
            'ix_tariffication_divisions_name_trgm',
            'name',
            postgresql_using='gin',
            postgresql_ops={'name': 'gin_trgm_ops'},
        ),
        {'schema': 'tariffication'},
    )

    name: Mapped[str] = mapped_column(sa.String)
    production_division_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.production_divisions.id', ondelete='RESTRICT'),
        nullable=True,
    )
    oks_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.oks.id', ondelete='RESTRICT'),
        nullable=True,
    )
    region_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.regions.id', ondelete='RESTRICT'),
        nullable=True,
    )
    railway_station_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.railway_stations.id', ondelete='RESTRICT'),
        nullable=True,
    )

    production_division: Mapped[ProductionDivision | None] = relationship(backref='divisions')
    oks: Mapped[OKS | None] = relationship(backref='divisions')
    region: Mapped[Region | None] = relationship(backref='divisions')
    railway_station: Mapped[RailwayStation | None] = relationship(backref='divisions')
