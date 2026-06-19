from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.app import AbstractApplication
from src.shared_kernel.application.outbox.abstract_outbox import AbstractOutbox
from src.tariffication.application.additional_transport_expenses.actions.create.action import (
    CreateAdditionalTransportExpenseAction,
)
from src.tariffication.application.additional_transport_expenses.actions.create.command import (
    CreateAdditionalTransportExpenseCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.create_parent.action import (
    CreateAdditionalTransportExpenseParentAction,
)
from src.tariffication.application.additional_transport_expenses.actions.create_parent.command import (
    CreateAdditionalTransportExpenseParentCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.create_parent.config import (
    CreateAdditionalTransportExpenseParentConfig,
)
from src.tariffication.application.additional_transport_expenses.actions.update.action import (
    UpdateAdditionalTransportExpenseAction,
)
from src.tariffication.application.additional_transport_expenses.actions.update.command import (
    UpdateAdditionalTransportExpenseCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.update_parent.action import (
    UpdateAdditionalTransportExpenseParentAction,
)
from src.tariffication.application.additional_transport_expenses.actions.update_parent.command import (
    UpdateAdditionalTransportExpenseParentCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.update_parent.config import (
    UpdateAdditionalTransportExpenseParentConfig,
)
from src.tariffication.application.config import TarifficationApplicationConfig
from src.tariffication.application.delivery_rate.actions.change_delivery_rate_status.action import (
    ChangeDeliveryRateStatusAction,
)
from src.tariffication.application.delivery_rate.actions.change_delivery_rate_status.command import (
    ChangeDeliveryRateStatusCommand,
)
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.action import CreateDeliveryRateAction
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.command import CreateDeliveryRateCommand
from src.tariffication.application.delivery_rate.actions.expire_delivery_rates.action import ExpireDeliveryRatesAction
from src.tariffication.application.delivery_rate.actions.expire_delivery_rates.command import ExpireDeliveryRatesCommand
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.action import UpdateDeliveryRateAction
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.command import UpdateDeliveryRateCommand
from src.tariffication.application.product_groups.actions.create.action import CreateProductGroupAction
from src.tariffication.application.product_groups.actions.create.command import CreateProductGroupCommand
from src.tariffication.application.product_groups.actions.create_parent.action import CreateProductGroupParentAction
from src.tariffication.application.product_groups.actions.create_parent.command import CreateProductGroupParentCommand
from src.tariffication.application.product_groups.actions.create_parent.config import CreateProductGroupParentConfig
from src.tariffication.application.product_groups.actions.update.action import UpdateProductGroupAction
from src.tariffication.application.product_groups.actions.update.command import UpdateProductGroupCommand
from src.tariffication.application.product_groups.actions.update_parent.action import UpdateProductGroupParentAction
from src.tariffication.application.product_groups.actions.update_parent.command import UpdateProductGroupParentCommand
from src.tariffication.application.product_groups.actions.update_parent.config import UpdateProductGroupParentConfig
from src.tariffication.application.user.actions.create_user.action import CreateUserAction
from src.tariffication.application.user.actions.create_user.command import CreateUserCommand
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.services.create.service import (
    CreateAdditionalTransportExpenseDomainService,
)
from src.tariffication.domain.additional_transport_expenses.services.create_parent.service import (
    CreateAdditionalTransportExpenseParentDomainService,
)
from src.tariffication.domain.additional_transport_expenses.services.update.service import (
    UpdateAdditionalTransportExpenseDomainService,
)
from src.tariffication.domain.additional_transport_expenses.services.update_parent.service import (
    UpdateAdditionalTransportExpenseParentDomainService,
)
from src.tariffication.domain.delivery_rate.repo import DeliveryRatesAbstractRepo
from src.tariffication.domain.delivery_rate.services.change_status.service import ChangeDeliveryRateStatusDomainService
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.service import CreateDeliveryRateDomainService
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.service import (
    ExpireDeliveryRatesDomainService,
)
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.service import UpdateDeliveryRateDomainService
from src.tariffication.domain.product_groups.repo import ProductGroupsAbstractRepo
from src.tariffication.domain.product_groups.services.create.service import CreateProductGroupDomainService
from src.tariffication.domain.product_groups.services.create_parent.service import CreateProductGroupParentDomainService
from src.tariffication.domain.product_groups.services.update.service import UpdateProductGroupDomainService
from src.tariffication.domain.product_groups.services.update_parent.service import UpdateProductGroupParentDomainService
from src.tariffication.domain.user.repo import UsersAbstractRepo
from src.tariffication.domain.user.services.create_user.service import CreateUserDomainService


class TarifficationApplication(AbstractApplication):
    def __init__(
        self,
        config: TarifficationApplicationConfig,
        logger: AbstractLogger,
        uow: AbstractUnitOfWork,
        outbox: AbstractOutbox,
        delivery_rates_repo: DeliveryRatesAbstractRepo,
        additional_transport_expenses_repo: AdditionalTransportExpensesAbstractRepo,
        product_groups_repo: ProductGroupsAbstractRepo,
        users_repo: UsersAbstractRepo,
    ):
        super().__init__(logger=logger)
        self.outbox = outbox
        self.uow = uow
        self.config = config

        self.delivery_rates_repo = delivery_rates_repo
        self.additional_transport_expenses_repo = additional_transport_expenses_repo
        self.product_groups_repo = product_groups_repo
        self.users_repo = users_repo
        self.register_actions()

    def register_actions(self):
        self.register_command_action(
            cmd_type=CreateDeliveryRateCommand,
            action=CreateDeliveryRateAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=CreateDeliveryRateDomainService(
                    repo=self.delivery_rates_repo,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=UpdateDeliveryRateCommand,
            action=UpdateDeliveryRateAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=UpdateDeliveryRateDomainService(
                    repo=self.delivery_rates_repo,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=ChangeDeliveryRateStatusCommand,
            action=ChangeDeliveryRateStatusAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=ChangeDeliveryRateStatusDomainService(
                    repo=self.delivery_rates_repo,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=ExpireDeliveryRatesCommand,
            action=ExpireDeliveryRatesAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=ExpireDeliveryRatesDomainService(
                    repo=self.delivery_rates_repo,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=CreateAdditionalTransportExpenseCommand,
            action=CreateAdditionalTransportExpenseAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=CreateAdditionalTransportExpenseDomainService(
                    repo=self.additional_transport_expenses_repo,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=CreateUserCommand,
            action=CreateUserAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=CreateUserDomainService(
                    repo=self.users_repo,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=CreateProductGroupCommand,
            action=CreateProductGroupAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=CreateProductGroupDomainService(repo=self.product_groups_repo),
            ),
        )
        self.register_command_action(
            cmd_type=UpdateProductGroupCommand,
            action=UpdateProductGroupAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=UpdateProductGroupDomainService(repo=self.product_groups_repo),
            ),
        )
        self.register_command_action(
            cmd_type=CreateProductGroupParentCommand,
            action=CreateProductGroupParentAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=CreateProductGroupParentDomainService(repo=self.product_groups_repo),
                config=CreateProductGroupParentConfig(max_nesting_depth=self.config.max_nesting_depth),
            ),
        )
        self.register_command_action(
            cmd_type=UpdateAdditionalTransportExpenseCommand,
            action=UpdateAdditionalTransportExpenseAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=UpdateAdditionalTransportExpenseDomainService(
                    repo=self.additional_transport_expenses_repo,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=CreateAdditionalTransportExpenseParentCommand,
            action=CreateAdditionalTransportExpenseParentAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=CreateAdditionalTransportExpenseParentDomainService(
                    repo=self.additional_transport_expenses_repo,
                ),
                config=CreateAdditionalTransportExpenseParentConfig(
                    max_nesting_depth=self.config.max_nesting_depth,
                ),
            ),
        )
        self.register_command_action(
            cmd_type=UpdateProductGroupParentCommand,
            action=UpdateProductGroupParentAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=UpdateProductGroupParentDomainService(repo=self.product_groups_repo),
                config=UpdateProductGroupParentConfig(max_nesting_depth=self.config.max_nesting_depth),
            ),
        )
        self.register_command_action(
            cmd_type=UpdateAdditionalTransportExpenseParentCommand,
            action=UpdateAdditionalTransportExpenseParentAction(
                uow=self.uow,
                outbox=self.outbox,
                logger=self.logger,
                domain_service=UpdateAdditionalTransportExpenseParentDomainService(
                    repo=self.additional_transport_expenses_repo,
                ),
                config=UpdateAdditionalTransportExpenseParentConfig(
                    max_nesting_depth=self.config.max_nesting_depth,
                ),
            ),
        )
