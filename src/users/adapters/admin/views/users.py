from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar

from src.shared_kernel.adapters.admin.base import MODEL_ATTR, AdminModelView
from src.users.adapters.db.models.users import Permission, Role, Session, User


class UserAdmin(AdminModelView, model=User):
    name = 'Пользователь'
    name_plural = 'Пользователи'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        User.email,
        User.full_name,
        User.phone,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        User.id,
        User.email,
        User.full_name,
        User.phone,
        User.position,
        User.role,
        User.is_active,
    ]
    column_details_list: ClassVar[Sequence[MODEL_ATTR]] = [
        User.id,
        User.email,
        User.last_name,
        User.first_name,
        User.middle_name,
        User.full_name,
        User.phone,
        User.position,
        User.comment,
        User.tn_id,
        User.is_active,
        User.role,
        User.permissions,
        User.created_at,
        User.updated_at,
    ]
    form_columns: ClassVar[Sequence[MODEL_ATTR]] = [
        User.email,
        User.last_name,
        User.first_name,
        User.middle_name,
        User.full_name,
        User.phone,
        User.position,
        User.comment,
        User.tn_id,
        User.is_active,
        User.role_id,
        User.permissions,
    ]


class RoleAdmin(AdminModelView, model=Role):
    name = 'Роль'
    name_plural = 'Роли'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Role.name,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Role.id,
        Role.name,
    ]
    column_details_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Role.id,
        Role.name,
        Role.permissions,
        Role.created_at,
        Role.updated_at,
    ]
    form_columns: ClassVar[Sequence[MODEL_ATTR]] = [
        Role.name,
        Role.permissions,
    ]


class PermissionAdmin(AdminModelView, model=Permission):
    name = 'Право доступа'
    name_plural = 'Права доступа'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Permission.code,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Permission.id,
        Permission.code,
    ]
    column_details_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Permission.id,
        Permission.code,
        Permission.roles,
        Permission.users,
        Permission.created_at,
        Permission.updated_at,
    ]
    form_columns: ClassVar[Sequence[MODEL_ATTR]] = [
        Permission.code,
    ]


class SessionAdmin(AdminModelView, model=Session):
    name = 'Сессия'
    name_plural = 'Сессии'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Session.token,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        Session.id,
        Session.token,
        Session.status,
        Session.expires_at,
        Session.user,
    ]
