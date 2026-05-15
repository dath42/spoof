import datetime as dt
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy import func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Единый базовый класс ORM-моделей для всех доменов."""

    __abstract__ = True

    id: Mapped[int] = mapped_column(sa.BigInteger, primary_key=True)
    created_at: Mapped[dt.datetime] = mapped_column(sa.DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[dt.datetime] = mapped_column(
        sa.DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )


class IsArchived(Base):
    """Абстрактная модель с признаком архивации"""

    __abstract__ = True

    is_archived: Mapped[bool] = mapped_column(sa.Boolean)


class IsExternal(Base):
    """Абстрактная модель с признаком внешнего объекта"""

    __abstract__ = True

    is_external: Mapped[bool] = mapped_column(sa.Boolean)


class GUID(Base):
    """Абстрактная модель с guid"""

    __abstract__ = True

    guid: Mapped[UUID] = mapped_column(sa.UUID, unique=True, index=True)


class Parent(Base):
    """Абстрактная модель с базовыми свойствами родительской модели"""

    __abstract__ = True

    name: Mapped[str] = mapped_column(sa.String)
    nested_depth: Mapped[int] = mapped_column(sa.SmallInteger)
