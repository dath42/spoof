from typing import Self

from pydantic import Field

from src.api.web.users.application.actions.get_profile.result import GetUserProfileResult
from src.api.web.users.common_enums import UserRoleEnum
from src.shared_kernel.adapters.schemas.base import OutputSchema
from src.users.domain.permissions import PermissionDomainEnum


class GetUserProfileWebResponse(OutputSchema):
    """Схема ответа получения профиля пользователя."""

    email: str = Field(
        description='Email пользователя',
        json_schema_extra={'example': 'example@example.com'},
    )
    last_name: str | None = Field(
        description='Фамилия пользователя',
        default=None,
        json_schema_extra={'example': 'Иванов'},
    )
    first_name: str | None = Field(
        description='Имя пользователя',
        default=None,
        json_schema_extra={'example': 'Иван'},
    )
    middle_name: str | None = Field(
        description='Отчество пользователя',
        default=None,
        json_schema_extra={'example': 'Иванович'},
    )
    full_name: str | None = Field(
        description='ФИО пользователя',
        default=None,
        json_schema_extra={'example': 'Иванов Иван Иванович'},
    )
    phone: str | None = Field(
        description='Телефон пользователя',
        default=None,
        json_schema_extra={'example': '+78005553535'},
    )
    position: str | None = Field(
        description='Должность пользователя',
        default=None,
        json_schema_extra={'example': 'Логист КЦ'},
    )
    role: UserRoleEnum = Field(description='Роль пользователя', json_schema_extra={'example': UserRoleEnum.LOGIST_KC})
    permissions: set[str] = Field(
        description='Права пользователя',
        json_schema_extra={'example': {PermissionDomainEnum.admin.system_settings.ro}},
    )

    @classmethod
    def from_result(cls: type[Self], dto: GetUserProfileResult) -> Self:
        return cls(
            email=dto.email,
            last_name=dto.last_name,
            first_name=dto.first_name,
            middle_name=dto.middle_name,
            full_name=dto.full_name,
            phone=dto.phone,
            position=dto.position,
            role=dto.role,
            permissions=dto.permissions,
        )
