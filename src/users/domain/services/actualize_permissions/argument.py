from dataclasses import dataclass

from shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class ActualizePermissionsArgument(Argument):
    pass
