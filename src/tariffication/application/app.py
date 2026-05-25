from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.app import AbstractApplication
from src.shared_kernel.application.outbox.abstract_outbox import AbstractOutbox
from src.tariffication.domain.repo import TarifficationAbstractRepo


class TarifficationApplication(AbstractApplication):
    def __init__(
        self,
        logger: AbstractLogger,
        uow: AbstractUnitOfWork,
        outbox: AbstractOutbox,
        repo: TarifficationAbstractRepo,
    ):
        super().__init__(logger=logger)
        self.outbox = outbox
        self.uow = uow
        self.repo = repo
        self.register_actions()

    def register_actions(self):
        # todo: будет реализован когда начнется работа над доменом
        pass
