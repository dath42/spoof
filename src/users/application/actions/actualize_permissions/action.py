from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.users.application.actions.actualize_permissions.command import ActualizePermissionsCommand
from src.users.domain.services.actualize_permissions.service import ActualizePermissionsDomainService


class ActualizePermissionsAction(AbstractCommandAction[ActualizePermissionsDomainService, None]):
    async def execute_command(self, cmd: ActualizePermissionsCommand) -> None:
        async with self.uow.use_session() as session, self.uow.use_transaction(session=session):
            try:
                domain_result = await self.domain_service.execute(argument=cmd.to_argument())
            except Exception as exc:
                self.logger.error(
                    f'Ошибка обновления списка прав и связей с ролями, {exc}',
                )
                raise
            await self.save_events(events=domain_result.events)
            self.logger.info(domain_result.message)
