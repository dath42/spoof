from src.shared_kernel.domain.services import AbstractDomainService
from src.users.domain.events.permissions_actualized import PermissionsActualizedDomainEvent
from src.users.domain.repo import UsersAbstractRepo
from src.users.domain.services.actualize_permissions.argument import ActualizePermissionsArgument
from src.users.domain.services.actualize_permissions.result import ActualizePermissionsDomainResult


class ActualizePermissionsDomainService(AbstractDomainService[UsersAbstractRepo]):
    async def execute(self, argument: ActualizePermissionsArgument) -> ActualizePermissionsDomainResult:
        await self.repo.update_permissions()
        return ActualizePermissionsDomainResult(
            events=[PermissionsActualizedDomainEvent()],
            message='Успешно обновлен список прав и связей с ролями',
        )
