from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class ActualizePermissionsArgument(Argument):
    pass
