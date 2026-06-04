from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class LoginArgument(Argument):
    code: str
    redirect_uri: str
