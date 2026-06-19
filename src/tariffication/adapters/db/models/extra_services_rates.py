from __future__ import annotations

import datetime as dt
from decimal import Decimal
from typing import Any

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared_kernel.adapters.db.model_base import GUID, Base, IsArchived, IsExternal, Parent
from src.shared_kernel.adapters.db.types import DecimalType, EnumType
from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.adapters.db.models.reference_books import Nomenclature, Region
from src.tariffication.adapters.db.models.users import ResponsiblePerson
from src.tariffication.domain.enums import (
    CounterpartyTypesEnum,
    ExtraServicesCountTypesEnum,
    FieldTypesEnum,
    FilterTypesEnum,
    StatusesEnum,
    VehicleTypesEnum,
)


class CartographicPolygonParent(Parent, Base):
    __tablename__ = 'cartographic_polygon_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.cartographic_polygon_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[CartographicPolygonParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='CartographicPolygonParent.id',
        back_populates='children',
    )
    children: Mapped[list[CartographicPolygonParent]] = relationship(foreign_keys=[parent_id], back_populates='parent')
    cartographic_polygons: Mapped[list[CartographicPolygon]] = relationship(back_populates='parent')

    def __str__(self):
        return f'Папка для картографического полигона id={self.id}, "{self.name}".'


class CartographicPolygon(IsExternal, IsArchived, GUID, Base):
    __tablename__ = 'cartographic_polygons'
    __table_args__ = (
        sa.Index(
            'ix_tariffication_cartographic_polygons_name_trgm',
            'name',
            postgresql_using='gin',
            postgresql_ops={'name': 'gin_trgm_ops'},
        ),
        {'schema': 'tariffication'},
    )

    name: Mapped[str] = mapped_column(sa.String)
    vehicle_type: Mapped[VehicleTypesEnum] = mapped_column(EnumType(VehicleTypesEnum))
    priority: Mapped[int] = mapped_column(sa.SmallInteger)
    polygon: Mapped[str] = mapped_column(sa.Text)
    region_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.regions.id', ondelete='RESTRICT'),
    )
    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.cartographic_polygon_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    region: Mapped[Region] = relationship(backref='cartographic_polygons')
    parent: Mapped[CartographicPolygonParent | None] = relationship(back_populates='cartographic_polygons')
    direction_conditions: Mapped[list[DirectionCondition]] = relationship(back_populates='cartographic_polygon')

    def __str__(self):
        return f'Картографический полигон id={self.id}, "{self.name}" (для {self.vehicle_type}).'


class AdditionalTransportExpenseParent(Parent, GUID, Base):
    __tablename__ = 'additional_transport_expense_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.additional_transport_expense_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[AdditionalTransportExpenseParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='AdditionalTransportExpenseParent.id',
        back_populates='children',
    )
    children: Mapped[list[AdditionalTransportExpenseParent]] = relationship(
        foreign_keys=[parent_id],
        back_populates='parent',
        lazy='selectin',
    )
    additional_transport_expenses: Mapped[list[AdditionalTransportExpense]] = relationship(
        back_populates='parent',
        lazy='selectin',
    )

    def __str__(self):
        return f'{self.name} ({self.id})'


class AdditionalTransportExpense(IsExternal, IsArchived, GUID, Base):
    __tablename__ = 'additional_transport_expenses'
    __table_args__ = (
        sa.Index(
            'ix_tariffication_additional_transport_expenses_name_gin',
            sa.text('name'),
            postgresql_using='gin',
            postgresql_ops={'name': 'gin_trgm_ops'},
        ),
        {'schema': 'tariffication'},
    )

    name: Mapped[str] = mapped_column(sa.String)
    vehicle_type: Mapped[VehicleTypesEnum] = mapped_column(EnumType(VehicleTypesEnum))
    is_delivery_rate: Mapped[bool | None] = mapped_column(sa.Boolean, nullable=None)
    nomenclature_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.nomenclatures.id', ondelete='RESTRICT'),
        nullable=True,
    )
    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.additional_transport_expense_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[AdditionalTransportExpenseParent | None] = relationship(
        back_populates='additional_transport_expenses',
    )
    direction_conditions: Mapped[list[DirectionCondition]] = relationship(
        back_populates='additional_transport_expense',
    )
    nomenclature: Mapped[Nomenclature | None] = relationship(backref='additional_transport_expenses', lazy='selectin')


class ExtraServicesUseConditionParent(Parent, Base):
    __tablename__ = 'extra_services_use_condition_parents'
    __table_args__ = ({'schema': 'tariffication'},)

    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.extra_services_use_condition_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )

    parent: Mapped[ExtraServicesUseConditionParent | None] = relationship(
        foreign_keys=[parent_id],
        remote_side='ExtraServicesUseConditionParent.id',
        back_populates='children',
    )
    children: Mapped[list[ExtraServicesUseConditionParent]] = relationship(
        foreign_keys=[parent_id],
        back_populates='parent',
        lazy='selectin',
    )
    extra_services_use_conditions: Mapped[list[ExtraServicesUseCondition]] = relationship(
        back_populates='parent',
        lazy='selectin',
    )


class ExtraServicesUseCondition(Base):
    __tablename__ = 'extra_services_use_conditions'
    __table_args__ = ({'schema': 'tariffication'},)

    name: Mapped[str] = mapped_column(sa.String)
    parent_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.extra_services_use_condition_parents.id', ondelete='RESTRICT'),
        nullable=True,
    )
    counterparty_type: Mapped[CounterpartyTypesEnum] = mapped_column(EnumType(CounterpartyTypesEnum))
    extra_services_count_type: Mapped[ExtraServicesCountTypesEnum] = mapped_column(
        EnumType(ExtraServicesCountTypesEnum),
    )
    extra_services_count: Mapped[int | None] = mapped_column(sa.SmallInteger, nullable=True)
    is_all_document_data_required: Mapped[bool] = mapped_column(sa.Boolean)
    cargo_owners_count_for_applying: Mapped[int] = mapped_column(sa.SmallInteger)
    is_applied_if_count_checkpoints: Mapped[bool] = mapped_column(sa.Boolean)
    is_applied_if_not_included_customer: Mapped[bool | None] = mapped_column(sa.Boolean, nullable=True)

    parent: Mapped[ExtraServicesUseConditionParent | None] = relationship(
        back_populates='extra_services_use_conditions',
        lazy='selectin',
    )
    use_condition_filters: Mapped[list[UseConditionFilter]] = relationship(
        back_populates='extra_services_use_condition',
        lazy='selectin',
    )
    direction_conditions: Mapped[list[DirectionCondition]] = relationship(
        back_populates='extra_services_use_condition',
    )


class UseConditionFilter(Base):
    __tablename__ = 'use_condition_filters'
    __table_args__ = ({'schema': 'tariffication'},)

    extra_services_use_condition_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.extra_services_use_conditions.id', ondelete='RESTRICT'),
    )
    filter_type: Mapped[FilterTypesEnum] = mapped_column(EnumType(FilterTypesEnum))
    field_type: Mapped[FieldTypesEnum] = mapped_column(EnumType(FieldTypesEnum))
    value: Mapped[dict[str, Any]] = mapped_column(JSONB)

    extra_services_use_condition: Mapped[ExtraServicesUseCondition] = relationship(
        back_populates='use_condition_filters',
    )


class ExtraServicesRate(IsExternal, GUID, Base):
    __tablename__ = 'extra_services_rates'
    __table_args__ = ({'schema': 'tariffication'},)

    status: Mapped[StatusesEnum] = mapped_column(EnumType(StatusesEnum))
    period_start_at: Mapped[dt.datetime] = mapped_column(sa.DateTime(timezone=True))
    period_end_at: Mapped[dt.datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    responsible_person_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.responsible_persons.id', ondelete='RESTRICT'),
    )
    counterparty_type: Mapped[CounterpartyTypesEnum] = mapped_column(EnumType(CounterpartyTypesEnum))
    currency: Mapped[CurrencyEnum] = mapped_column(EnumType(CurrencyEnum))
    is_currency_conversion_enabled: Mapped[bool] = mapped_column(sa.Boolean)
    comment: Mapped[str | None] = mapped_column(sa.Text, nullable=True)

    responsible_person: Mapped[ResponsiblePerson] = relationship(backref='extra_services_rates', lazy='selectin')
    direction_conditions: Mapped[list[DirectionCondition]] = relationship(
        back_populates='extra_services_rate',
        lazy='selectin',
    )


class DirectionCondition(Base):
    __tablename__ = 'direction_conditions'
    __table_args__ = (
        sa.CheckConstraint(
            '(nomenclature_id IS NOT NULL AND additional_transport_expense_id IS NULL) OR '
            '(nomenclature_id IS NULL AND additional_transport_expense_id IS NOT NULL)',
            name='ck_direction_condition_exclusive_target',
        ),
        {'schema': 'tariffication'},
    )

    extra_services_rate_id: Mapped[int] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.extra_services_rates.id', ondelete='RESTRICT'),
    )
    region_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.regions.id', ondelete='RESTRICT'),
        nullable=True,
    )
    nomenclature_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.nomenclatures.id', ondelete='RESTRICT'),
        nullable=True,
    )
    additional_transport_expense_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.additional_transport_expenses.id', ondelete='RESTRICT'),
        nullable=True,
    )
    cartographic_polygon_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.cartographic_polygons.id', ondelete='RESTRICT'),
        nullable=True,
    )
    extra_services_use_condition_id: Mapped[int | None] = mapped_column(
        sa.BigInteger,
        sa.ForeignKey('tariffication.extra_services_use_conditions.id', ondelete='RESTRICT'),
        nullable=True,
    )
    sum: Mapped[Decimal] = mapped_column(DecimalType)
    vat: Mapped[VATEnum] = mapped_column(EnumType(VATEnum))

    extra_services_rate: Mapped[ExtraServicesRate] = relationship(back_populates='direction_conditions')
    region: Mapped[Region | None] = relationship(backref='direction_conditions', lazy='selectin')
    nomenclature: Mapped[Nomenclature | None] = relationship(backref='direction_conditions', lazy='selectin')
    additional_transport_expense: Mapped[AdditionalTransportExpense | None] = relationship(
        back_populates='direction_conditions',
        lazy='selectin',
    )
    cartographic_polygon: Mapped[CartographicPolygon | None] = relationship(back_populates='direction_conditions')
    extra_services_use_condition: Mapped[ExtraServicesUseCondition | None] = relationship(
        back_populates='direction_conditions',
        lazy='selectin',
    )
