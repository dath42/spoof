from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.app import AbstractApplication
from src.shared_kernel.application.outbox.abstract_outbox import AbstractOutbox
from src.users.application.actions.actualize_permissions.action import ActualizePermissionsAction
from src.users.application.actions.actualize_permissions.command import ActualizePermissionsCommand
from src.users.domain.repo import UsersAbstractRepo
from src.users.domain.services.actualize_permissions.service import ActualizePermissionsDomainService


class UsersApplication(AbstractApplication):
    def __init__(
        self,
        logger: AbstractLogger,
        uow: AbstractUnitOfWork,
        outbox: AbstractOutbox,
        repo: UsersAbstractRepo,
    ):
        super().__init__(logger=logger)
        self.outbox = outbox
        self.uow = uow
        self.repo = repo
        self.register_actions()

    def register_actions(self):
        self.register_command_action(
            cmd_type=ActualizePermissionsCommand,
            action=ActualizePermissionsAction(
                uow=self.uow,
                logger=self.logger,
                outbox=self.outbox,
                domain_service=ActualizePermissionsDomainService(repo=self.repo),
            ),
        )
