from __future__ import annotations

from datetime import datetime
from typing import Any

from src.shared_kernel.adapters.schemas.base import OutputSchema


class RefreshTokenResponse(OutputSchema):
    token: str
    expires_at: datetime

    @classmethod
    def from_result(cls, obj: Any) -> RefreshTokenResponse:
        return cls(token=obj.session_token, expires_at=obj.expires_at)
