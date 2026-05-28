from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult
from src.users.domain.events.permissions_actualized import PermissionsActualizedDomainEvent


@dataclass(frozen=True)
class ActualizePermissionsDomainResult(DomainResult):
    events: list[PermissionsActualizedDomainEvent]
