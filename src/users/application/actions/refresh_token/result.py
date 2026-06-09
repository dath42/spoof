from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class RefreshTokenResult(Result):
    session_token: UUID
    expires_at: datetime
