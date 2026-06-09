from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class RefreshTokenArgument(Argument):
    user_id: int
