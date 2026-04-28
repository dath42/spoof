from __future__ import annotations

from typing import Any

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.domain.exceptions import DomainException, InternalException


class ExceptionResponse(BaseSchema):
    message: str = Field(description='Сообщение ошибки', json_schema_extra={'example': 'Произошла ошибка'})
    code: str | None = Field(default=None, description='Код ошибки', json_schema_extra={'example': 'UNKNOWN_EXCEPTION'})
    details: dict[str, Any] | None = Field(
        default=None,
        description='Дополнительные сведения об ошибке',
        json_schema_extra={'example': {'field': 'value'}},
    )

    @classmethod
    def from_exception(cls, exc: DomainException | InternalException) -> ExceptionResponse:
        return cls(
            message=str(exc),
            code=exc.code,
            details=exc.details,
        )
