from __future__ import annotations

import datetime as dt
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared_kernel.adapters.db.model_base import GUID, Base, IsExternal
from src.shared_kernel.adapters.db.types import DecimalType, EnumType
from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.adapters.db.models.reference_books import ProductGroup, RailwayStation, Region, VehicleType
from src.tariffication.adapters.db.models.users import ResponsiblePerson
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    GrossWeightTypesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)


m2m_delivery_rate_region = sa.Table(
    'm2m_delivery_rate_region',
    Base.metadata,
    sa.Column(
        'delivery_rate_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.delivery_rates.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    sa.Column(
        'region_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.regions.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    schema='tariffication',
)

m2m_delivery_rate_railway_station = sa.Table(
    'm2m_delivery_rate_railway_station',
    Base.metadata,
    sa.Column(
        'delivery_rate_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.delivery_rates.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    sa.Column(
        'railway_station_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.railway_stations.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    schema='tariffication',
)


class DeliveryRate(IsExternal, GUID, Base):
    __tablename__ = 'delivery_rates'
    __table_args__ = (
        sa.Index(
            'ix_tariffication_delivery_rates_comment_trgm',
            'comment',
            postgresql_using='gin',
            postgresql_ops={'comment': 'gin_trgm_ops'},
        ),
        {'schema': 'tariffication'},
    )

    status: Mapped[StatusesEnum] = mapped_column(EnumType(StatusesEnum))
    period_start_at: Mapped[dt.datetime] = mapped_column(sa.DateTime(timezone=True))
    period_end_at: Mapped[dt.datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    transportation_type: Mapped[TransportationTypesEnum] = mapped_column(EnumType(TransportationTypesEnum))
    delivery_rule: Mapped[DeliveryRulesEnum] = mapped_column(EnumType(DeliveryRulesEnum))
    time_control_type: Mapped[TimeControlTypesEnum] = mapped_column(EnumType(TimeControlTypesEnum))
    currency: Mapped[CurrencyEnum] = mapped_column(EnumType(CurrencyEnum))
    responsible_person_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.responsible_persons.id', ondelete='RESTRICT'),
    )
    is_time_in_hours: Mapped[bool] = mapped_column(sa.Boolean())
    comment: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    is_sum_include_vat: Mapped[bool | None] = mapped_column(sa.Boolean(), nullable=True)
    loading_places_view: Mapped[str | None] = mapped_column(sa.String, nullable=True)

    responsible_person: Mapped[ResponsiblePerson] = relationship(backref='delivery_rates', lazy='noload')
    directions_cost: Mapped[list[DirectionCost]] = relationship(back_populates='delivery_rate', lazy='noload')
    regions: Mapped[list[Region]] = relationship(
        secondary=m2m_delivery_rate_region,
        backref='delivery_rates',
        lazy='noload',
    )
    railway_stations: Mapped[list[RailwayStation]] = relationship(
        secondary=m2m_delivery_rate_railway_station,
        backref='delivery_rates',
        lazy='noload',
    )


m2m_product_group_direction_cost = sa.Table(
    'm2m_product_group_direction_cost',
    Base.metadata,
    sa.Column(
        'direction_cost_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.directions_cost.id', ondelete='CASCADE'),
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

m2m_vehicle_type_direction_cost = sa.Table(
    'm2m_vehicle_type_direction_cost',
    Base.metadata,
    sa.Column(
        'direction_cost_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.directions_cost.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    sa.Column(
        'vehicle_type_id',
        sa.BigInteger(),
        sa.ForeignKey('tariffication.vehicle_types.id', ondelete='CASCADE'),
        primary_key=True,
    ),
    schema='tariffication',
)


class DirectionCost(Base):
    __tablename__ = 'directions_cost'
    __table_args__ = (
        sa.CheckConstraint(
            '(region_id IS NOT NULL AND railway_station_id IS NULL) OR '
            '(region_id IS NULL AND railway_station_id IS NOT NULL)',
            name='ck_directions_cost_exclusive_target',
        ),
        {'schema': 'tariffication'},
    )

    delivery_rate_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.delivery_rates.id', ondelete='CASCADE'),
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
    customer_delivery_cost: Mapped[Decimal] = mapped_column(DecimalType)
    expeditor_delivery_cost: Mapped[Decimal] = mapped_column(DecimalType)
    vat: Mapped[VATEnum] = mapped_column(EnumType(VATEnum))
    gross_weight: Mapped[GrossWeightTypesEnum | None] = mapped_column(
        EnumType(GrossWeightTypesEnum), nullable=True
    )
    search_time: Mapped[Decimal] = mapped_column(DecimalType)
    delivery_time: Mapped[Decimal] = mapped_column(DecimalType)

    delivery_rate: Mapped[DeliveryRate] = relationship(back_populates='directions_cost')
    region: Mapped[Region | None] = relationship(backref='directions_cost', lazy='noload')
    railway_station: Mapped[RailwayStation | None] = relationship(backref='directions_cost', lazy='noload')
    vehicle_types: Mapped[list[VehicleType]] = relationship(
        secondary=m2m_vehicle_type_direction_cost,
        backref='directions_cost',
        lazy='noload',
    )
    product_groups: Mapped[list[ProductGroup]] = relationship(
        secondary=m2m_product_group_direction_cost,
        backref='directions_cost',
        lazy='noload',
    )
