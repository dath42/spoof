from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.app import AbstractApplication
from src.shared_kernel.application.outbox.abstract_outbox import AbstractOutbox
from src.users.application.actions.actualize_permissions.action import ActualizePermissionsAction
from src.users.application.actions.actualize_permissions.command import ActualizePermissionsCommand
from src.users.application.actions.cleanup_sessions.action import CleanupSessionsAction
from src.users.application.actions.cleanup_sessions.command import CleanupSessionsCommand
from src.users.application.actions.create_superuser.action import CreateSuperuserAction
from src.users.application.actions.create_superuser.command import CreateSuperuserCommand
from src.users.application.actions.create_superuser.config import CreateSuperuserConfig
from src.users.application.actions.login.action import LoginAction
from src.users.application.actions.login.command import LoginCommand
from src.users.application.actions.logout.action import LogoutAction
from src.users.application.actions.logout.command import LogoutCommand
from src.users.application.actions.refresh_token.action import RefreshTokenAction
from src.users.application.actions.refresh_token.command import RefreshTokenCommand
from src.users.application.config import UsersApplicationConfig
from src.users.domain.repo import DigitalProfileAbstractRepo, PasswordHasherAbstractRepo, UsersAbstractRepo
from src.users.domain.services.actualize_permissions.service import ActualizePermissionsDomainService
from src.users.domain.services.cleanup_sessions.service import CleanupSessionsDomainService
from src.users.domain.services.create_superuser.service import CreateSuperuserDomainService
from src.users.domain.services.login.service import LoginDomainService
from src.users.domain.services.logout.service import LogoutDomainService
from src.users.domain.services.refresh_token.service import RefreshTokenDomainService


class UsersApplication(AbstractApplication):
    def __init__(
        self,
        config: UsersApplicationConfig,
        logger: AbstractLogger,
        outbox: AbstractOutbox,
        digital_profile_repo: DigitalProfileAbstractRepo,
        password_hasher_repo: PasswordHasherAbstractRepo,
        repo: UsersAbstractRepo,
        uow: AbstractUnitOfWork,
    ):
        super().__init__(logger=logger)
        self.outbox = outbox
        self.config = config
        self.uow = uow
        self.repo = repo
        self.password_hasher_repo = password_hasher_repo
        self.digital_profile_repo = digital_profile_repo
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
        self.register_command_action(
            cmd_type=CreateSuperuserCommand,
            action=CreateSuperuserAction(
                uow=self.uow,
                logger=self.logger,
                outbox=self.outbox,
                domain_service=CreateSuperuserDomainService(
                    password_hasher_repo=self.password_hasher_repo,
                    repo=self.repo,
                ),
                config=CreateSuperuserConfig(
                    admin_default_pass=self.config.admin_default_pass,
                    admin_default_email=self.config.admin_default_email,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=LoginCommand,
            action=LoginAction(
                uow=self.uow,
                logger=self.logger,
                outbox=self.outbox,
                domain_service=LoginDomainService(repo=self.repo, digital_profile_repo=self.digital_profile_repo),
            ),
        )
        self.register_command_action(
            cmd_type=LogoutCommand,
            action=LogoutAction(
                uow=self.uow,
                logger=self.logger,
                outbox=self.outbox,
                domain_service=LogoutDomainService(repo=self.repo),
            ),
        )
        self.register_command_action(
            cmd_type=CleanupSessionsCommand,
            action=CleanupSessionsAction(
                uow=self.uow,
                logger=self.logger,
                outbox=self.outbox,
                domain_service=CleanupSessionsDomainService(repo=self.repo),
            ),
        )
        self.register_command_action(
            cmd_type=RefreshTokenCommand,
            action=RefreshTokenAction(
                uow=self.uow,
                logger=self.logger,
                outbox=self.outbox,
                domain_service=RefreshTokenDomainService(
                    repo=self.repo,
                    digital_profile_repo=self.digital_profile_repo,
                ),
            ),
        )
