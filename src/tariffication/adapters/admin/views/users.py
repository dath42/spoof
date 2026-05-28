from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar

from src.shared_kernel.adapters.admin.base import MODEL_ATTR, AdminModelView
from src.tariffication.adapters.db.models.users import ResponsiblePerson, TarifficationUser


class UserAdmin(AdminModelView, model=TarifficationUser):
    name = 'Пользователь'
    name_plural = 'Пользователи'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        TarifficationUser.email,
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        TarifficationUser.id,
        TarifficationUser.email,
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
