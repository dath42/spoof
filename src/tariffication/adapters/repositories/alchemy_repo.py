from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.tariffication.domain.repo import TarifficationAbstractRepo


class TarifficationAlchemyRepo(TarifficationAbstractRepo, AlchemyBaseRepo):
    pass
