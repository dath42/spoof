from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class LogoutArgument(Argument):
    session_id: int
    user_id: int
