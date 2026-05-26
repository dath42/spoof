from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar

from src.shared_kernel.adapters.admin.base import MODEL_ATTR, AdminModelView
from src.tariffication.adapters.db.models.users import ResponsiblePerson, User


class UserAdmin(AdminModelView, model=User):
    name = 'Пользователь'
    name_plural = 'Пользователи'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        User.email,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        User.id,
        User.email,
    ]


class ResponsiblePersonAdmin(AdminModelView, model=ResponsiblePerson):
    name = 'Ответственный'
    name_plural = 'Ответственные'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ResponsiblePerson.full_name,
        ResponsiblePerson.email,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        ResponsiblePerson.id,
        ResponsiblePerson.full_name,
        ResponsiblePerson.email,
        ResponsiblePerson.oks,
    ]
