from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class CreateUserArgument(Argument):
    id: int
    email: str
