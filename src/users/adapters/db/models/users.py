from __future__ import annotations

from datetime import datetime
from uuid import UUID as UUIDType

from sqlalchemy import (
    UUID,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    String,
    Table,
    Text,
    UniqueConstraint,
    column,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.adapters.db.types import EnumType
from src.users.domain.enums import SessionStatusEnum


m2m_role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', ForeignKey('users.roles.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', ForeignKey('users.permissions.id', ondelete='CASCADE'), primary_key=True),
    schema='users',
)

m2m_user_permissions = Table(
    'user_permissions',
    Base.metadata,
    Column('user_id', ForeignKey('users.users.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', ForeignKey('users.permissions.id', ondelete='CASCADE'), primary_key=True),
    schema='users',
)


class User(Base):
    __tablename__ = 'users'
    __table_args__ = ({'schema': 'users'},)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True, default=None)
    last_name: Mapped[str | None] = mapped_column(String(128), nullable=True, default=None)
    first_name: Mapped[str | None] = mapped_column(String(128), nullable=True, default=None)
    middle_name: Mapped[str | None] = mapped_column(String(128), nullable=True, default=None)
    full_name: Mapped[str | None] = mapped_column(String(512), nullable=True, index=True, default=None)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True, default=None)
    position: Mapped[str | None] = mapped_column(String(256), nullable=True, default=None)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True, default=None)
    tn_id: Mapped[UUIDType | None] = mapped_column(UUID(as_uuid=True), nullable=True, default=None)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    role_id: Mapped[int] = mapped_column(
        ForeignKey('users.roles.id', ondelete='RESTRICT'),
        nullable=False,
        index=True,
    )
    role: Mapped[Role] = relationship(back_populates='users', lazy='noload')
    permissions: Mapped[list[Permission]] = relationship(
        secondary=m2m_user_permissions,
        back_populates='users',
        lazy='noload',
    )
    sessions: Mapped[list[Session]] = relationship(
        back_populates='user',
        cascade='all, delete-orphan',
        lazy='noload',
    )

    def __str__(self) -> str:
        return self.email


class Role(Base):
    __table_args__ = ({'schema': 'users'},)
    __tablename__ = 'roles'
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    users: Mapped[list[User]] = relationship(back_populates='role', lazy='noload')
    permissions: Mapped[list[Permission]] = relationship(
        secondary=m2m_role_permissions,
        back_populates='roles',
        lazy='noload',
    )

    def __str__(self) -> str:
        return self.name


class Permission(Base):
    __tablename__ = 'permissions'
    __table_args__ = ({'schema': 'users'},)
    code: Mapped[str] = mapped_column(String(256), nullable=False, unique=True, index=True)
    roles: Mapped[list[Role]] = relationship(
        secondary=m2m_role_permissions,
        back_populates='permissions',
        lazy='noload',
    )
    users: Mapped[list[User]] = relationship(
        secondary=m2m_user_permissions,
        back_populates='permissions',
        lazy='noload',
    )

    def __str__(self) -> str:
        return self.code


class Session(Base):
    __tablename__ = 'sessions'
    __table_args__ = (
        UniqueConstraint('token', name='uq_sessions_token'),
        Index(
            'idx_users_sessions_active_expires_at',
            'expires_at',
            postgresql_where=(column('status', String) == SessionStatusEnum.ACTIVE.value),
        ),
        Index(
            'idx_users_sessions_expired_or_revoked_or_replaced',
            'status',
            postgresql_where=column('status', String).in_(
                [
                    SessionStatusEnum.REVOKED.value,
                    SessionStatusEnum.EXPIRED.value,
                    SessionStatusEnum.REPLACED.value,
                ],
            ),
        ),
        {'schema': 'users'},
    )
    token: Mapped[UUIDType] = mapped_column(UUID(as_uuid=True), nullable=False, index=True)
    status: Mapped[SessionStatusEnum] = mapped_column(EnumType(SessionStatusEnum))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    refresh_token: Mapped[str] = mapped_column(String(4096), nullable=False)
    user_id: Mapped[int] = mapped_column(
        ForeignKey('users.users.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    user: Mapped[User] = relationship(back_populates='sessions', lazy='noload')

    def __str__(self) -> str:
        return f'{self.token} ({self.status})'
