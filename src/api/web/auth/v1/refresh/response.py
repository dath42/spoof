from __future__ import annotations

from datetime import datetime
from uuid import UUID

from src.shared_kernel.adapters.schemas.base import OutputSchema
from src.users.application.actions.refresh_token.result import RefreshTokenResult


class RefreshTokenResponse(OutputSchema):
    token: UUID
    expires_at: datetime

    @classmethod
    def from_result(cls, obj: RefreshTokenResult) -> RefreshTokenResponse:
        return cls(token=obj.session_token, expires_at=obj.expires_at)
