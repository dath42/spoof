from src.api.web.tariffication.actions_mapping import tariffication_actions_mapping
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.tariffication.application.repo import TarifficationForReadAbstractRepo
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.app import AbstractApplication


class APIApplication(AbstractApplication):
    def __init__(
        self,
        logger: AbstractLogger,
        uow: AbstractUnitOfWork,
        tariffication_repo: TarifficationForReadAbstractRepo,
        tariffication_api_config: TarifficationApiApplicationConfig,
    ):
        super().__init__(logger=logger)
        self.uow = uow
        self.tariffication_repo = tariffication_repo
        self.tariffication_api_config = tariffication_api_config
        self.register_actions()

    def register_actions(self):
        self.register_tariffication_actions()

    def register_tariffication_actions(self):
        for query, action in tariffication_actions_mapping.items():
            self.register_query_action(
                query_type=query,
                action=action(
                    uow=self.uow,
                    logger=self.logger,
                    repo=self.tariffication_repo,
                    config=self.tariffication_api_config,
                ),
            )
