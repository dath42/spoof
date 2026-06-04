from pydantic import BaseModel, ConfigDict, Field


class DigitalProfileSchema(BaseModel):
    """Схема с данными пользователя, пришедшими из системы ЦП"""

    model_config = ConfigDict(populate_by_name=True)

    department: str | None = Field(description='Департамент полученный из ADFS', default=None)
    description: str | None = Field(description='Описание', default=None)
    sid: str | None = Field(description='SID из ADFS', default=None)
    exp: int = Field(description='Дата и время истечения действия токена')
    iat: int = Field(description='Дата и время выдачи токена')
    email: str = Field(description='Email пользователя в системе', default=None)
    first_name: str | None = Field(description='Имя пользователя', alias='firstname', default=None)
    last_name: str | None = Field(description='Фамилия пользователя', alias='lastname', default=None)
    patronymic: str | None = Field(description='Отчество пользователя', alias='middlename', default=None)
    status: str | None = Field(description='Статус', default=None)
    timezone: str | None = Field(description='Часовой пояс', default=None)
    phone: str | None = Field(description='Контакатный номер пользователя', default=None)
    tn_id: str | None = Field(description='ID в ЦП', alias='sub', default=None)
    position: str | None = Field(description='Должность пользователя ', default=None)
    refresh_token: str = Field(description='Токен обновления авторизации')
