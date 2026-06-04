from __future__ import annotations

from datetime import datetime
from uuid import UUID

from src.shared_kernel.adapters.schemas.base import OutputSchema
from src.users.application.actions.login.result import LoginResult


class LoginResponse(OutputSchema):
    token: UUID
    expires_at: datetime

    @classmethod
    def from_result(cls, obj: LoginResult) -> LoginResponse:
        return cls(token=obj.session_token, expires_at=obj.expires_at)
