from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, RootModel
from pydantic.alias_generators import to_camel

from src.shared_kernel.application.command import Command
from src.shared_kernel.application.query import Query
from src.shared_kernel.application.result import Result


class BaseSchema(BaseModel):
    """Базовая схема Pydantic"""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        serialize_by_alias=True,
    )


class BaseRootSchema(RootModel):
    """Корневая схема (обёртка над одним типом); те же правила имён, что у BaseSchema."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class InputQuery(BaseSchema):
    """Параметры HTTP query, собранные в одну Pydantic-модель.

    В эндпоинте указывайте модель через ``Annotated[..., Query()]``, чтобы FastAPI
    разобрал query-string в поля модели (без ``Query()`` на каждом поле)::

        from typing import Annotated

        from fastapi import Query

        class ItemsQuery(InputQuery):
            limit: int = 10
            offset: int = 0

        @app.get("/items/")
        async def read_items(params: Annotated[ItemsQuery, Query()]):
            return params
    """

    def to_query(self) -> Query:
        pass


class InputSchema(BaseSchema):
    """Корневая схема для запроса"""

    def to_command(self) -> Command:
        pass


class OutputSchema[ResultType: Result](BaseSchema):
    """Корневая схема для ответа"""

    @classmethod
    def from_result(cls: type[Self], dto: ResultType) -> Self: ...


class IDSchema(BaseSchema):
    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})
